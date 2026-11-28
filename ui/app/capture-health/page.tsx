import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { CaptureHealthPanel } from "@/features/capture/CaptureHealthPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function CaptureHealthPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Evidence capture
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 900 }}>
            Find recorded failures while collecting evidence.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="No recorded failures does not prove successful capture"
          description="The journal records the collection stage and error type, not timestamps, complete capture, durable storage or delivery."
        />
        <CaptureHealthPanel />
      </Space>
    </AppShell>
  );
}
