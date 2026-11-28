import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { ClaimCatalogPanel } from "@/features/claims/ClaimCatalogPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function ClaimsPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">Reports</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Reports
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 840 }}>
            Find a report by its claim, evaluation decision, verification status or candidate. Open a report or compare two.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="About these reports"
          description="Reports are checked against workspace records. This list is not a reliability score or permission to act."
        />
        <ClaimCatalogPanel />
      </Space>
    </AppShell>
  );
}
