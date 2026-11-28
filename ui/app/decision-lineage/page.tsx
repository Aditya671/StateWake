import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { DecisionLineagePanel } from "@/features/decisions/DecisionLineagePanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function DecisionLineagePage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Decision history &amp; evidence
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 960 }}>
            See which inputs support a recorded decision, what differed and how recovery was recorded.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Evidence links are not authorization"
          description="Verified links establish recorded relationships, not external facts or permission to act."
        />
        <DecisionLineagePanel />
      </Space>
    </AppShell>
  );
}
