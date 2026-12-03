import { persist } from "./transport.mjs";

const save = document.querySelector("#save");
const status = document.querySelector("#status");
save.addEventListener("click", async () => {
  save.disabled = true;
  try {
    status.textContent = await persist();
    save.textContent = "Entry saved";
  } catch {
    status.textContent = "Save failed";
  } finally {
    save.disabled = false;
  }
});
