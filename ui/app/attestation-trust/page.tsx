import { Alert, Space } from "antd";
import { AppShell } from "@/components/AppShell";
import { AttestationTrustPanel } from "@/features/trust/AttestationTrustPanel";
import { Paragraph, Title } from "@/components/AntdTypography";

export default function AttestationTrustPage() {
  return (
    <AppShell>
      <Space direction="vertical" size={20} style={{ width: "100%" }}>
        <div>
          <div className="sw-kicker">StateWake</div>
          <Title style={{ margin: "4px 0 8px" }}>
            Signatures &amp; trust
          </Title>
          <Paragraph type="secondary" style={{ maxWidth: 920 }}>
            Check recorded attestations, signing evidence and key status.
          </Paragraph>
        </div>
        <Alert
          type="info"
          showIcon
          message="Signature verification and current trust are separate"
          description="Older records may lack signing evidence. Where recorded, signing bindings can be verified against the recorded trust state. Current key status and an externally trusted event timestamp are separate."
        />
        <AttestationTrustPanel />
      </Space>
    </AppShell>
  );
}
