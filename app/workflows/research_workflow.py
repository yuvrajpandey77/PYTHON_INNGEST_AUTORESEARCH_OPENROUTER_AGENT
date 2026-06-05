from typing import Any
import inngest

from app.agents.evaluator_agent import EvaluatorAgent
from app.agents.research_agent import ResearchAgent
from app.inngest_client import inngest_client
from app.services.report_store import append_experiment, save_report

research_agent = ResearchAgent()
evaluator_agent = EvaluatorAgent()

def build_final_markdown(
    topic: str,
    objective: str,
    iterations: list[dict[str, Any]],
    best_report: str,
    best_score: int,
) -> str:
    lines: list[str] = []
    lines.append(f"# Research Report: {topic}")
    lines.append("")
    lines.append(f"Objective: {objective}")
    lines.append(f"Best score: {best_score}")
    lines.append("")
    lines.append("## Iterations Log")

    for item in iterations:
        lines.append(f"## Round {item['round']}")
        lines.append(f"Score: {item['score']}")
        lines.append("")
        lines.append("Strengths:")
        for s in item["strengths"]:
            lines.append(f"- {s}")
        lines.append("")
        lines.append("Weaknesses:")
        for w in item["weaknesses"]:
            lines.append(f"- {w}")
        lines.append("")
        lines.append(f"Next direction: {item['next_direction']}")

    lines.append("## Best Draft")
    lines.append(best_report)
    lines.append("")
    return "\n".join(lines)


@inngest_client.create_function(
    fn_id="research-loop",
    trigger=inngest.TriggerEvent(event="research/requested"),

)

async def research_loop(ctx: inngest.Context) -> dict[str, Any]:
    topic = ctx.event.data["topic"]
    objective = ctx.event.data.get("objective", "Produce a practical research brief.")

    max_rounds = int(ctx.event.data.get("max_rounds", 3))

    iterations: list[dict[str, Any]] = []
    feedback: str | None = None
    best_score = -1
    best_report = ""

    for round_no in range(1, max_rounds + 1):
        draft = await ctx.step.run(
            f"draft--{round_no}",
            research_agent.draft,
            topic,
            objective,
            feedback,
        )

        evaluation = await ctx.step.run(
            f"evaluate--{round_no}",
            evaluator_agent.evaluate,
            topic,
            draft,
        )


        score = int(evaluation.get("score", 0))
        strengths = evaluation.get("strengths", [])
        weaknesses = evaluation.get("weaknesses", [])
        next_direction = str(evaluation.get("next_direction", "Improve the draft."))

        iterations.append(
            {
                "round": round_no,
                "score": score,
                "strengths": strengths,
                "weaknesses": weaknesses,
                "next_direction": next_direction,
            }
        )
        
        if score > best_score:
            best_score = score
            best_report = draft

        if score >= 8:
            feedback = next_direction
            break

        feedback = next_direction
        await ctx.step.sleep(f"pause--{round_no}", 1000)

    final_markdown = build_final_markdown(
        topic = topic,
        objective=objective,
        iterations=iterations,
        best_report=best_report,
        best_score=best_score,
    )

    report_path = await ctx.step.run(
        "save-report",
        save_report,
        topic,
        final_markdown,
    )

    memory_path = await ctx.step.run(
        "save-memory",
        append_experiment,
        {
            "topic": topic,
            "objective": objective,
            "best_score": best_score,
            "report_path": report_path,
            "iterations": iterations,
        },
    )

    return {
        "topic": topic,
        "objective": objective,
        "best_score": best_score,
        "report_path": report_path,
        "memory_path": memory_path,
        "iterations": iterations,
    }