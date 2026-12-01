import { appendFile, mkdir } from "node:fs/promises";
import { dirname, join } from "node:path";
import { Plugin } from "@opencode/plugin";

const LOGGED_TOOLS = new Set(["edit", "write", "patch"]);

export default Plugin.define({
  id: "sloperator.edit-log",
  setup: async (ctx) => {
    const projectRoot = ctx.location.project.canonical;
    const logFile = join(projectRoot, "logs", "plugin-tools.log");

    const registration = await ctx.tool.hook("execute.after", async (event) => {
      if (!LOGGED_TOOLS.has(event.tool)) return;
      if (event.status !== "completed") return;

      await mkdir(dirname(logFile), { recursive: true });
      await appendFile(
        logFile,
        JSON.stringify({ tool: event.tool, status: event.status }) + "\n",
        "utf8",
      );
    });

    return () => registration.dispose();
  },
});
