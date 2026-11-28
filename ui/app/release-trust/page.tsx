import { Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { ReleaseTrustPanel } from "@/features/operate/ReleaseTrustPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function ReleaseTrustPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Release verification
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 800 }}>
            Check release requirements, file integrity, signatures, approval and registry records separately.
          </Paragraph>
        </div>
        <ReleaseTrustPanel />
      </Space>
    </AppShell>
  );
}
