import { redirect } from "react-router";
import { listProjects } from "~/lib/api";

export async function clientLoader() {
  const [first] = await listProjects();
  return redirect(first ? `/projects/${first.id}` : "/");
}

export default function Home() {
  return null;
}
