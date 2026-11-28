"use client";

import { presentError } from "@/lib/semantics/errors";

import { Alert, Card, Empty, List, Skeleton, Space, Typography } from "antd";
import { useEffect, useState } from "react";
import { StateFacet } from "@/components/StateFacet";
import { StateMetricCard } from "@/components/cards/StateWakeCards";
import { getOverview } from "@/lib/api/client";
import type { OverviewProjection } from "@/lib/api/dto";
import { StateWakeApiError } from "@/lib/api/errors";

export function OverviewPanel() {
  const [overview, setOverview] = useState<OverviewProjection | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    getOverview(controller.signal)
      .then((value) => {
        setOverview(value);
        setError(null);
      })
      .catch((caught: unknown) => {
        if (controller.signal.aborted) return;
        setError(
          caught instanceof StateWakeApiError
            ? presentError(caught).description
            : "The StateWake overview could not be loaded.",
        );
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);

  if (loading) {
    return <Skeleton active paragraph={{ rows: 5 }} />;
  }
  if (error) {
    return (
      <Alert
        type="warning"
        showIcon
        message="Workspace overview unavailable"
        description={`${error} You can still open a report by its ID. Dashboard totals are unavailable.`}
      />
    );
  }
  if (!overview) return null;

  const metric = overview.metrics;
  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <div className="sw-overview-grid">
        <StateMetricCard
          label="Reports evaluated"
          value={metric.reports_evaluated}
          helper={`Based on ${overview.scope.denominator} recorded reports`}
          tone="info"
        />
        <StateMetricCard
          label="Reports needing human decisions"
          value={metric.human_decisions_pending}
          helper="Based on recorded approval and decision fields"
          tone="warning"
        />
        <StateMetricCard
          label="Reports missing evidence"
          value={metric.reports_missing_evidence}
          helper="Reports with one or more missing evidence entries"
          tone="danger"
        />
        <StateMetricCard
          label="Verified reports"
          value={metric.verified_reports}
          helper="Recorded as verified; approval is separate"
          tone="success"
        />
      </div>

      <Card className="sw-panel-card" bordered={false} title="Recent verification reports">
        {overview.recent_reports.length === 0 ? (
          <Empty
            image={Empty.PRESENTED_IMAGE_SIMPLE}
            description="No reports found in this workspace"
          />
        ) : (
          <List
            dataSource={overview.recent_reports}
            renderItem={(item) => (
              <List.Item
                className="sw-recent-report"
                
              >
                <div className="sw-recent-main">
                  <a href={`/claims/${item.record_id}`}>{item.claim}</a>
                  <Typography.Text type="secondary" className="mono sw-machine">
                    {item.candidate.id}
                  </Typography.Text>
                </div>
                <Space wrap>
                  <StateFacet value={item.decision} />
                  <StateFacet value={item.verified ? "verified" : "unverified"} />
                  <StateFacet value={item.approval_status} />
                </Space>
              </List.Item>
            )}
          />
        )}
      </Card>

      <Typography.Text type="secondary" className="sw-overview-footnote">
        Scope: {overview.scope.resource} · deduplicated by {overview.scope.deduplication_key}
        {overview.as_of ? ` · as of ${overview.as_of}` : ""}. These are report counts, not a reliability score.
      </Typography.Text>
    </Space>
  );
}
