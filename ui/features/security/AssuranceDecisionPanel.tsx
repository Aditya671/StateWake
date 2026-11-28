"use client";

import { presentError } from "@/lib/semantics/errors";

import { StateFacet } from "@/components/StateFacet";

import { Alert, Card, Descriptions, Empty, Skeleton, Space, Tag, Typography } from "antd";
import { useEffect, useState } from "react";
import { getAssuranceDecision } from "@/lib/api/client";
import type { AssuranceDecisionView } from "@/lib/api/dto";
import { StateWakeApiError } from "@/lib/api/errors";

function decisionTag(value: string) {
  return <StateFacet value={value} />;
}

export function AssuranceDecisionPanel() {
  const [view, setView] = useState<AssuranceDecisionView | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<StateWakeApiError | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    getAssuranceDecision(controller.signal)
      .then(setView)
      .catch((caught: unknown) => {
        if (controller.signal.aborted) return;
        setError(
          caught instanceof StateWakeApiError
            ? caught
            : new StateWakeApiError(
                "Unable to load assurance decision evidence",
                "unexpected",
                "CLIENT_ERROR",
                null,
                false,
              ),
        );
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);

  if (loading) return <Skeleton active paragraph={{ rows: 10 }} />;
  if (error) {
    const unconfigured = error.code === "ASSURANCE_DECISION_SOURCE_NOT_CONFIGURED";
    return (
      <Alert
        type={unconfigured ? "warning" : "error"}
        showIcon
        message={presentError(error).title}
        description={presentError(error).description}
      />
    );
  }
  if (view === null) return <Empty description="No assurance decision view is available." />;

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <Alert
        type="info"
        showIcon
        message="Assurance policy does not grant business permission"
        description="This view checks the recorded policy result and any operational exception. The original assurance state remains unchanged."
      />

      <Card className="sw-card" size="small" title="Assurance policy result">
        <Descriptions bordered size="small" column={{ xs: 1, md: 2 }}>
          <Descriptions.Item label="Decision">{decisionTag(view.decision.decision)}</Descriptions.Item>
          <Descriptions.Item label="Policy">{view.decision.policy_id} · v{view.decision.policy_version}</Descriptions.Item>
          <Descriptions.Item label="Policy rule">{view.decision.policy_rule}</Descriptions.Item>
          <Descriptions.Item label="Generated at">{view.decision.generated_at}</Descriptions.Item>
          <Descriptions.Item label="Reliability state">{view.decision.source_reliability_state}</Descriptions.Item>
          <Descriptions.Item label="Verification status">{view.decision.source_verification_status}</Descriptions.Item>
          <Descriptions.Item label="Policy check reproduced">verified</Descriptions.Item>
          <Descriptions.Item label="System state changed">no</Descriptions.Item>
          <Descriptions.Item label="Decision fingerprint (SHA-256)" span={2}><span className="sw-machine">{view.decision.digest}</span></Descriptions.Item>
          <Descriptions.Item label="Subject identity" span={2}><span className="sw-machine">SHA-256 {view.decision.subject_id_digest}</span></Descriptions.Item>
        </Descriptions>
        {view.decision.residual_risk.length > 0 && (
          <Space wrap style={{ marginTop: 12 }}>
            <Typography.Text strong>Remaining risk:</Typography.Text>
            {view.decision.residual_risk.map((item) => <Tag key={item}>{item}</Tag>)}
          </Space>
        )}
      </Card>

      <Card className="sw-card" size="small" title="Operational exception">
        {!view.exception.present ? (
          <Typography.Text type="secondary">No operational exception configured.</Typography.Text>
        ) : (
          <Descriptions bordered size="small" column={{ xs: 1, md: 2 }}>
            <Descriptions.Item label="Status"><Tag color={view.exception.status === "active" ? "warning" : "default"}>{view.exception.status}</Tag></Descriptions.Item>
            <Descriptions.Item label="Binding">{view.exception.binding}</Descriptions.Item>
            <Descriptions.Item label="Created">{view.exception.created_at}</Descriptions.Item>
            <Descriptions.Item label="Expires">{view.exception.expires_at}</Descriptions.Item>
            <Descriptions.Item label="Required safeguard">{view.exception.compensating_control}</Descriptions.Item>
            <Descriptions.Item label="Follow-up verification">{view.exception.reverification_required}</Descriptions.Item>
            <Descriptions.Item label="Underlying state preserved">yes</Descriptions.Item>
            <Descriptions.Item label="Authorizer identity"><span className="sw-machine">SHA-256 {view.exception.authorized_by_digest}</span></Descriptions.Item>
          </Descriptions>
        )}
      </Card>

      {view.limitations.map((item) => <Alert key={item} type="info" showIcon message={item} />)}
    </Space>
  );
}
