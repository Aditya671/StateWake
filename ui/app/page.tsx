import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { ClaimLookup } from "@/features/claims/ClaimLookup";
import { OverviewPanel } from "@/features/overview/OverviewPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function HomePage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Overview
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 760 }}>
            See verification results, missing evidence and reports that need human decisions.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Verification and approval are separate"
          description="Report counts come from stored verification reports. Reviewing or approving a report does not change verification or publish a release."
        />
        <OverviewPanel />
        <ClaimLookup />
      </Space>
    </AppShell>
  );
}
