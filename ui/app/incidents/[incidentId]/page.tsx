import { Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { IncidentDetailPanel } from "@/features/incidents/IncidentDetailPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default async function IncidentDetailPage({
  params,
}: {
  params: Promise<{ incidentId: string }>;
}) {
  const { incidentId } = await params;
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">Investigate · Incident detail</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Incident details
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 860 }}>
            See recorded events, preserved evidence, recovery and follow-up verification for this incident.
          </Paragraph>
        </div>
        <IncidentDetailPanel incidentId={incidentId} />
      </Space>
    </AppShell>
  );
}
