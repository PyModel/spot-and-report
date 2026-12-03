export async function persist() {
  const send = () => fetch("/entries", { method: "POST" });
  await send();
  const response = await send();
  if (!response.ok) throw new Error("Save rejected");
  return "Entry stored";
}
