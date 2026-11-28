import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { ReliabilityProofPanel } from "@/features/proofs/ReliabilityProofPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function ProofBundlePage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Reliability proofs
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 960 }}>
            Inspect the configured proof package and independent verification result.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Verification has a defined scope"
          description="Verified proof relationships do not establish external factual correctness, external trust or permission to act."
        />
        <ReliabilityProofPanel />
      </Space>
    </AppShell>
  );
}
