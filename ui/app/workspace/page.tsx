import { Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { WorkspaceOperationsPanel } from "@/features/operate/WorkspaceOperationsPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function WorkspacePage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Workspace
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 800 }}>
            Check stored records, storage, integrity and backup information.
          </Paragraph>
        </div>
        <WorkspaceOperationsPanel />
      </Space>
    </AppShell>
  );
}
