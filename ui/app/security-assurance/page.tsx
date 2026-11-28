import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { SecurityAssurancePanel } from "@/features/security/SecurityAssurancePanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function SecurityAssurancePage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Security audit
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 920 }}>
            Review recorded security events and available service configuration.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Recorded security information"
          description="This view does not certify live host security."
        />
        <SecurityAssurancePanel />
      </Space>
    </AppShell>
  );
}
