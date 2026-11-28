import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { IncidentPortfolioPanel } from "@/features/incidents/IncidentPortfolioPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function IncidentsPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Incidents
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 860 }}>
            Find recorded incidents and investigate evidence, recovery and follow-up checks.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Recorded incident history"
          description="This view describes stored events, not live system health or inferred causes."
        />
        <IncidentPortfolioPanel />
      </Space>
    </AppShell>
  );
}
