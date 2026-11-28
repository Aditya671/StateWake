"use client";

import { technicalLabel } from "@/lib/semantics/state";

import { presentError } from "@/lib/semantics/errors";

import { Alert, Card, Descriptions, List, Skeleton, Space, Table, Typography } from "antd";
import { useEffect, useState } from "react";
import { StateIdentityCard, StateMetricCard } from "@/components/cards/StateWakeCards";
import { getValidationStudy } from "@/lib/api/client";
import type { ValidationStudyView } from "@/lib/api/dto";


function percent(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

export function ValidationStudyPanel() {
  const [data, setData] = useState<ValidationStudyView | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<{ title: string; description: string } | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    getValidationStudy(controller.signal)
      .then((value) => {
        setData(value);
        setError(null);
      })
      .catch((caught: unknown) => {
        if (controller.signal.aborted) return;
        setError(presentError(caught));
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);

  if (loading) return <Skeleton active paragraph={{ rows: 8 }} />;
  if (error) return <Alert type="warning" showIcon message={error.title} description={error.description} />;
  if (!data) return null;

  const injected = data.metrics.reduce((sum, metric) => sum + metric.injected_fault_count, 0);
  const detected = data.metrics.reduce((sum, metric) => sum + metric.detected_fault_count, 0);
  const falsePositives = data.metrics.reduce((sum, metric) => sum + metric.false_positive_count, 0);

  return (
    <Space direction="vertical" size={18} style={{ width: "100%" }}>
      <Alert
        type="info"
        showIcon
        message="Recorded controlled test study"
        description="These are recorded test results, not a live benchmark. They apply only to the tested workloads, configurations and faults."
      />

      <div className="sw-overview-grid">
        <StateMetricCard label="Recorded test cases" value={data.case_count} helper="Recorded controlled test cases" tone="info" />
        <StateMetricCard label="Compared configurations" value={data.baselines.length} helper="Compared configurations" />
        <StateMetricCard label="Injected fault occurrences" value={injected} helper={`${detected} detected across configurations`} tone="warning" />
        <StateMetricCard label="False alarms" value={falsePositives} helper="Across clean cases in all configurations" tone={falsePositives ? "danger" : "success"} />
      </div>

      <div className="sw-grid">
        <StateIdentityCard label="Study ID" value={data.study_id} tag={data.study_kind} />
        <StateIdentityCard label="Study digest" value={data.study_digest} />
      </div>

      <Card className="sw-panel-card" bordered={false} title="Results by configuration">
        <Table
          rowKey={(row) => row.baseline}
          pagination={false}
          dataSource={data.metrics}
          scroll={{ x: 1050 }}
          columns={[
            { title: "Configuration", dataIndex: "baseline", render: (value: string) => technicalLabel(value) },
            { title: "Cases", dataIndex: "case_count" },
            {
              title: "Evidence checks supported",
              render: (_, row) => <span>{percent(row.verification_coverage)} <Typography.Text type="secondary">({row.checkable_property_count}/{row.verification_coverage_denominator})</Typography.Text></span>,
            },
            {
              title: "Fault detection",
              render: (_, row) => <span>{percent(row.fault_detection_rate)} <Typography.Text type="secondary">({row.detected_fault_count}/{row.fault_detection_denominator})</Typography.Text></span>,
            },
            {
              title: "False alarm rate",
              render: (_, row) => <span>{percent(row.false_positive_rate)} <Typography.Text type="secondary">({row.false_positive_count}/{row.false_positive_denominator})</Typography.Text></span>,
            },
          ]}
        />
      </Card>

      <div className="sw-grid">
        <Card className="sw-panel-card" bordered={false} title="Test scope">
          <Descriptions column={1} size="small">
            <Descriptions.Item label="Workloads">{data.workloads.length}</Descriptions.Item>
            <Descriptions.Item label="Fault types">{data.faults.length}</Descriptions.Item>
            <Descriptions.Item label="Recorded cases">{data.case_count}</Descriptions.Item>
            <Descriptions.Item label="Study type">{data.study_kind}</Descriptions.Item>
          </Descriptions>
        </Card>
        <Card className="sw-panel-card" bordered={false} title="Limitations">
          <List size="small" dataSource={data.limitations} renderItem={(item) => <List.Item>{item}</List.Item>} />
        </Card>
      </div>
    </Space>
  );
}
