import { Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { ValidationStudyPanel } from "@/features/operate/ValidationStudyPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function ValidationPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Test results
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 800 }}>
            Compare recorded controlled test results.
          </Paragraph>
        </div>
        <ValidationStudyPanel />
      </Space>
    </AppShell>
  );
}
