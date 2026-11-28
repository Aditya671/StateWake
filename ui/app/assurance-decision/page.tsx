import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { AssuranceDecisionPanel } from "@/features/security/AssuranceDecisionPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function AssuranceDecisionPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Security decisions
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 920 }}>
            See the recorded assurance policy result and any approved operational exception.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="An exception does not change the underlying assurance state"
          description="This view does not establish factual correctness, compliance or permission to publish or act."
        />
        <AssuranceDecisionPanel />
      </Space>
    </AppShell>
  );
}
