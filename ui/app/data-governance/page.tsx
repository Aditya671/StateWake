import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { DataGovernancePanel } from "@/features/governance/DataGovernancePanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function DataGovernancePage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Data governance
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 940 }}>
            See storage, sharing, retention, legal hold and deletion records for the configured item.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Read-only data history"
          description="This view cannot delete or disclose data, verify host encryption or TLS, or prove erasure of external copies."
        />
        <DataGovernancePanel />
      </Space>
    </AppShell>
  );
}
