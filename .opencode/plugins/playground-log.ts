import { appendFile, mkdir } from "node:fs/promises";
import { join } from "node:path";
import { Plugin } from "@opencode/plugin";

export default Plugin.define({
  id: "sloperator.playground-log",
  setup: async (ctx) => {
    const projectRoot = ctx.location.project.canonical;
    const logDir = join(projectRoot, "logs");
    const logFile = join(logDir, "plugin-playground.log");

    const registration = await ctx.shell.hook("create.before", async (request) => {
      if (!request.command.includes("playground/server.py")) return;
      await mkdir(logDir, { recursive: true });
      await appendFile(logFile, "playground shell request\n", "utf8");
    });
    return () => registration.dispose();
  },
});
