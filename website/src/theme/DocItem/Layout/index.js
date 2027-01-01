// A page of the documentation. The first page (docs/<language>/README.md) is a list for GitHub and for the guide inside
// Mehteran; on the site it is the start page of the documentation.
import {useDoc, useDocsVersion} from "@docusaurus/plugin-content-docs/client";
import Layout from "@theme-original/DocItem/Layout";
import DocsHome from "../../../components/DocsHome";

export default function DocItemLayout(props) {
  const {metadata} = useDoc();
  const {version} = useDocsVersion();
  return metadata.id === "README" && version === "current" ? <DocsHome /> : <Layout {...props} />;
}
