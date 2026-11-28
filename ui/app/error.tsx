"use client";

import { Button, Result } from "antd";

export default function ErrorPage({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return <Result status="error" title="Page could not load" subTitle="No StateWake verification result has been changed." extra={<Button onClick={reset}>Try again</Button>} />;
}
