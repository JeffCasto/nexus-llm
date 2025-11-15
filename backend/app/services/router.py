"""Core routing logic with meta-coordinator"""
import json
import time
import hashlib
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from app.db.models import Model, TelemetryLog, ProviderType
from app.schemas import RouteRequest, RouteResponse, RoutingDecision, RouteConstraints
from app.clients.vllm_client import VLLMClient
from app.clients.claude_client import ClaudeClient
from app.clients.openai_client import OpenAIClient
from app.config import settings


class RouterService:
    """Intelligent routing service with meta-coordinator"""

    def __init__(self, db: Session):
        self.db = db
        self._init_clients()

    def _init_clients(self):
        """Initialize LLM clients"""
        self.vllm_client = VLLMClient(settings.vllm_endpoint)

        self.claude_client = None
        if settings.claude_api_key:
            self.claude_client = ClaudeClient(settings.claude_api_key)

        self.openai_client = None
        if settings.openai_api_key:
            self.openai_client = OpenAIClient(settings.openai_api_key)

    async def route(self, request: RouteRequest) -> RouteResponse:
        """
        Main routing function:
        1. Use meta-coordinator to analyze task
        2. Select optimal model
        3. Execute request
        4. Log telemetry
        """
        start_time = time.time()

        try:
            # Step 1: Get routing decision from meta-coordinator
            routing_decision = await self._get_routing_decision(request)

            # Step 2: Get the selected model from database
            selected_model = self.db.query(Model).filter(
                Model.name == routing_decision.selected_model,
                Model.is_active == True
            ).first()

            if not selected_model:
                # Try fallback model
                if routing_decision.fallback_model:
                    selected_model = self.db.query(Model).filter(
                        Model.name == routing_decision.fallback_model,
                        Model.is_active == True
                    ).first()

                if not selected_model:
                    raise Exception("No available models found")

            # Step 3: Execute request on selected model
            model_start_time = time.time()
            llm_response = await self._execute_on_model(
                selected_model,
                request.task,
                context=request.context
            )
            model_latency = int((time.time() - model_start_time) * 1000)

            # Step 4: Calculate cost
            tokens_used = llm_response["tokens_used"]
            cost = (tokens_used / 1000) * selected_model.cost_per_1k_tokens

            # Step 5: Update model statistics
            selected_model.total_requests += 1
            selected_model.total_tokens_used += tokens_used
            selected_model.total_cost += cost

            # Update average latency (rolling average)
            if selected_model.avg_latency_ms == 0:
                selected_model.avg_latency_ms = model_latency
            else:
                selected_model.avg_latency_ms = (
                    selected_model.avg_latency_ms * 0.9 + model_latency * 0.1
                )

            # Step 6: Log telemetry
            self._log_telemetry(
                request=request,
                routing_decision=routing_decision,
                selected_model=selected_model.name,
                response=llm_response["response"],
                latency_ms=model_latency,
                tokens_used=tokens_used,
                cost=cost,
                success=True
            )

            self.db.commit()

            total_latency = int((time.time() - start_time) * 1000)

            return RouteResponse(
                response=llm_response["response"],
                model_used=selected_model.name,
                latency_ms=total_latency,
                tokens_used=tokens_used,
                cost=cost,
                routing_decision=routing_decision,
                success=True
            )

        except Exception as e:
            error_msg = str(e)
            print(f"Routing error: {error_msg}")

            # Log failed attempt
            self._log_telemetry(
                request=request,
                routing_decision=routing_decision if 'routing_decision' in locals() else None,
                selected_model=routing_decision.selected_model if 'routing_decision' in locals() else "unknown",
                response="",
                latency_ms=int((time.time() - start_time) * 1000),
                tokens_used=0,
                cost=0.0,
                success=False,
                error_message=error_msg
            )

            self.db.commit()

            return RouteResponse(
                response="",
                model_used="none",
                latency_ms=int((time.time() - start_time) * 1000),
                tokens_used=0,
                cost=0.0,
                routing_decision=routing_decision if 'routing_decision' in locals() else RoutingDecision(
                    selected_model="none",
                    reasoning="Error occurred before routing",
                    complexity_score=5,
                    estimated_tokens=0
                ),
                success=False,
                error_message=error_msg
            )

    async def _get_routing_decision(self, request: RouteRequest) -> RoutingDecision:
        """Use meta-coordinator to decide which model to use"""

        # Get all active models
        active_models = self.db.query(Model).filter(Model.is_active == True).all()

        # Build model catalog for coordinator
        model_catalog = []
        for model in active_models:
            model_catalog.append({
                "name": model.name,
                "provider": model.provider.value,
                "cost_per_1k_tokens": model.cost_per_1k_tokens,
                "avg_latency_ms": model.avg_latency_ms,
                "capabilities": model.capabilities,
                "context_window": model.context_window
            })

        # Build coordinator prompt
        coordinator_prompt = self._build_coordinator_prompt(
            task=request.task,
            constraints=request.constraints,
            model_catalog=model_catalog
        )

        # Call coordinator model
        try:
            coordinator_response = await self.vllm_client.generate(
                prompt=coordinator_prompt,
                max_tokens=500,
                temperature=0.3,
                model=settings.coordinator_model
            )

            # Parse JSON response
            response_text = coordinator_response["response"]

            # Extract JSON from response (in case there's extra text)
            json_start = response_text.find("{")
            json_end = response_text.rfind("}") + 1

            if json_start >= 0 and json_end > json_start:
                json_text = response_text[json_start:json_end]
                decision_data = json.loads(json_text)

                return RoutingDecision(
                    selected_model=decision_data.get("selected_model"),
                    reasoning=decision_data.get("reasoning", ""),
                    complexity_score=decision_data.get("complexity_score", 5),
                    estimated_tokens=decision_data.get("estimated_tokens", 1000),
                    fallback_model=decision_data.get("fallback_model")
                )
            else:
                raise ValueError("No JSON found in coordinator response")

        except Exception as e:
            print(f"Coordinator error: {e}")
            # Fallback to simple heuristic
            return self._simple_routing_fallback(request, active_models)

    def _build_coordinator_prompt(
        self,
        task: str,
        constraints: Optional[RouteConstraints],
        model_catalog: List[Dict[str, Any]]
    ) -> str:
        """Build prompt for meta-coordinator"""

        prompt = f"""You are a meta-coordinator for an LLM routing system. Your job is to analyze a user task and select the most appropriate model to handle it.

Available models:
{json.dumps(model_catalog, indent=2)}

User task: "{task}"

Constraints:
"""

        if constraints:
            if constraints.max_cost is not None:
                prompt += f"- Maximum cost: ${constraints.max_cost}\n"
            if constraints.max_latency_ms is not None:
                prompt += f"- Maximum latency: {constraints.max_latency_ms}ms\n"
            if constraints.required_capabilities:
                prompt += f"- Required capabilities: {', '.join(constraints.required_capabilities)}\n"
        else:
            prompt += "- None\n"

        prompt += """
Analyze the task and respond with a JSON object containing:
{
  "selected_model": "exact model name from catalog",
  "reasoning": "brief explanation of why this model was chosen",
  "complexity_score": 1-10 (1=trivial, 10=very complex),
  "estimated_tokens": estimated number of tokens needed,
  "fallback_model": "alternative model name if primary fails"
}

Consider:
1. Task complexity (simple queries vs complex reasoning)
2. Required capabilities (vision, code, math, reasoning)
3. Cost constraints
4. Latency requirements
5. Local models are free but may have quality tradeoffs
6. API models cost money but offer higher quality

Respond ONLY with the JSON object, no other text.
"""

        return prompt

    def _simple_routing_fallback(
        self,
        request: RouteRequest,
        active_models: List[Model]
    ) -> RoutingDecision:
        """Simple heuristic-based routing when coordinator fails"""

        # Filter models by constraints
        eligible_models = active_models

        if request.constraints:
            if request.constraints.required_capabilities:
                eligible_models = [
                    m for m in eligible_models
                    if all(
                        m.capabilities.get(cap, False)
                        for cap in request.constraints.required_capabilities
                    )
                ]

            if request.constraints.max_cost is not None:
                # Estimate 1000 tokens usage
                eligible_models = [
                    m for m in eligible_models
                    if m.cost_per_1k_tokens * 1 <= request.constraints.max_cost
                ]

            if request.constraints.max_latency_ms is not None:
                eligible_models = [
                    m for m in eligible_models
                    if m.avg_latency_ms <= request.constraints.max_latency_ms
                ]

        if not eligible_models:
            eligible_models = active_models

        # Prefer local models for simple tasks, API models for complex ones
        task_lower = request.task.lower()
        is_complex = any(word in task_lower for word in ["analyze", "explain", "complex", "detailed", "reasoning"])

        if is_complex:
            # Sort by quality (higher cost usually means better quality)
            eligible_models.sort(key=lambda m: m.cost_per_1k_tokens, reverse=True)
        else:
            # Sort by cost (prefer cheaper/free models)
            eligible_models.sort(key=lambda m: m.cost_per_1k_tokens)

        selected = eligible_models[0]
        fallback = eligible_models[1] if len(eligible_models) > 1 else None

        return RoutingDecision(
            selected_model=selected.name,
            reasoning="Fallback heuristic routing (coordinator unavailable)",
            complexity_score=7 if is_complex else 3,
            estimated_tokens=1000,
            fallback_model=fallback.name if fallback else None
        )

    async def _execute_on_model(
        self,
        model: Model,
        task: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute the task on the selected model"""

        # Build full prompt with context if provided
        full_prompt = task
        if context:
            full_prompt = f"Context: {context}\n\nTask: {task}"

        # Route to appropriate client
        if model.provider == ProviderType.LOCAL_VLLM:
            return await self.vllm_client.generate(
                prompt=full_prompt,
                model=model.name
            )
        elif model.provider == ProviderType.CLAUDE:
            if not self.claude_client:
                raise Exception("Claude API key not configured")
            return await self.claude_client.generate(
                prompt=full_prompt,
                model=model.name
            )
        elif model.provider == ProviderType.OPENAI:
            if not self.openai_client:
                raise Exception("OpenAI API key not configured")
            return await self.openai_client.generate(
                prompt=full_prompt,
                model=model.name
            )
        else:
            raise Exception(f"Unknown provider: {model.provider}")

    def _log_telemetry(
        self,
        request: RouteRequest,
        routing_decision: Optional[RoutingDecision],
        selected_model: str,
        response: str,
        latency_ms: int,
        tokens_used: int,
        cost: float,
        success: bool,
        error_message: Optional[str] = None
    ):
        """Log request to telemetry database"""

        # Create task hash for deduplication analysis
        task_hash = hashlib.sha256(request.task.encode()).hexdigest()[:64]

        log = TelemetryLog(
            task_hash=task_hash,
            task_preview=request.task[:200],
            constraints=request.constraints.dict() if request.constraints else {},
            selected_model=selected_model,
            fallback_used=False,  # TODO: track actual fallback usage
            fallback_model=routing_decision.fallback_model if routing_decision else None,
            routing_reasoning=routing_decision.reasoning if routing_decision else "",
            complexity_score=routing_decision.complexity_score if routing_decision else 5,
            estimated_tokens=routing_decision.estimated_tokens if routing_decision else 0,
            response_preview=response[:200],
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            cost=cost,
            success=success,
            error_message=error_message
        )

        self.db.add(log)
