from pydantic import BaseModel, Field
from typing import List, Any, Optional


class MetricComparison(BaseModel):
    metric_name: str = Field(description="Name of the metric or cost metric being compared (e.g., 'Duration', 'Memory Used', 'Cost')")
    unit: str = Field(description="Unit of measurement (e.g., 'ms', '%', 'USD')")
    baseline_value: float = Field(description="Value calculated from the baseline period (e.g., Before Deployment)")
    comparison_value: float = Field(description="Value calculated from the comparison period (e.g., After Deployment)")
    percentage_change: float = Field(description="The percentage change")


class TimeWindow(BaseModel):
    start_timestamp: str = Field(description="ISO 8601 start timestamp of the analysis window")
    end_timestamp: str = Field(description="ISO 8601 end timestamp of the analysis window")
    label: str = Field(description="Context label for this window (e.g., 'Version 1.2 (Pre-deployment)', 'Version 1.3 (Current)')")


class ComparativeStudy(BaseModel):
    study_title: str = Field(description="Title of the comparison (e.g., 'Impact of Deployment on 2024-02-16')")
    baseline_window: TimeWindow = Field(description="The time period used as the baseline for comparison")
    comparison_window: TimeWindow = Field(description="The time period used to measure the impact")
    metrics: List[MetricComparison] = Field(description="List of specific metrics compared for this study")
    observation: str = Field(description="A textual summary of what was observed in this comparison (e.g., 'Latency increased by 20% after deployment')")


class BaseFinding(BaseModel):
    type: str = Field(description="The optimization recommendation classified type")
    issue: str = Field(description="Description of the issue found")
    comparative_study: Optional[ComparativeStudy] = Field(default=None, description="Detailed comparison between two time periods if applicable (e.g. before/after deployment)")
    recommendations: List[str] = Field(description="A list of recommendations. Each recommendation is a free form text field describing how to solve this issue")


class PerformanceFinding(BaseFinding):
    pass


class CostFinding(BaseFinding):
    cost_forecast: str = Field(description="Forecast of what the cost may look like in the future if the recommendation/fix is applied")


class OptimizationFindings(BaseModel):
    resource_name: str = Field(description="Name of the AWS resource")
    resource_arn: str = Field(description="ARN of the AWS resource")
    config: dict[str, Any] = Field(description="A key value of static configurations of the resource in question")
    summary: str
    performance_findings: List[PerformanceFinding]
    cost_findings: List[CostFinding]