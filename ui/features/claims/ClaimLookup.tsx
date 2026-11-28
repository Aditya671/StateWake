"use client";

import { Button, Card, Form, Input, Space, Typography } from "antd";
import { useRouter } from "next/navigation";

const RECORD_ID = /^[0-9a-f]{64}$/;

export function ClaimLookup() {
  const router = useRouter();
  return (
    <Card className="sw-card">
      <Typography.Title level={2} style={{ marginTop: 0 }}>Open a verification report</Typography.Title>
      <Typography.Paragraph type="secondary">
        Enter the 64-character report ID, or browse reports to find it.
      </Typography.Paragraph>
      <Form<{ recordId: string }>
        layout="vertical"
        onFinish={({ recordId }) => router.push(`/claims/${recordId.trim()}`)}
      >
        <Form.Item
          label="Report ID"
          name="recordId"
          rules={[
            { required: true, message: "Enter a report ID" },
            { validator: (_, value: string | undefined) => value && RECORD_ID.test(value.trim()) ? Promise.resolve() : Promise.reject(new Error("Enter 64 lowercase hexadecimal characters (0–9, a–f).")) },
          ]}
        >
          <Input className="mono" autoComplete="off" spellCheck={false} placeholder="64-character report ID" />
        </Form.Item>
        <Space wrap>
          <Button type="primary" htmlType="submit">Open report</Button>
          <Button onClick={() => router.push("/claims")}>Browse reports</Button>
        </Space>
      </Form>
    </Card>
  );
}
