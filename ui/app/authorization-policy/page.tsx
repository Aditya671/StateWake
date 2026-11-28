import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { AccessAuthorizationPanel } from "@/features/security/AccessAuthorizationPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function AuthorizationPolicyPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Access checks
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 920 }}>
            See whether the recorded request meets the configured access policy.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Identity is supplied by the host"
          description="This policy check does not authenticate the caller, verify MFA, sessions, TLS or tenant isolation, or grant broader authority."
        />
        <AccessAuthorizationPanel />
      </Space>
    </AppShell>
  );
}
