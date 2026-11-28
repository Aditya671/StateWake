import Link from "next/link";
import { Result } from "antd";

export default function NotFound() {
  return <Result status="404" title="Page not found" subTitle="Return to the overview to find a report." extra={<Link href="/">Go to overview</Link>} />;
}
