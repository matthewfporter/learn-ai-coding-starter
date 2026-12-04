import { spawn } from "node:child_process";
import { resolve } from "node:path";
import { Plugin } from "@opencode/plugin";

interface RunSlopResult {
  stdout: string;
  stderr: string;
  exitCode: number | null;
}

const TIMEOUT_MS = 60_000;

function runSlop(cwd: string, filePath: string): Promise<RunSlopResult> {
  return new Promise((done) => {
    const child = spawn("uv", ["run", "--no-active", "sloperator.py", filePath], {
      cwd,
      env: process.env,
    });

    let stdout = "";
    let stderr = "";
    let settled = false;

    const finish = (result: RunSlopResult) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      done(result);
    };

    const timer = setTimeout(() => {
      stderr += `\nrun_slop: timed out after ${TIMEOUT_MS}ms`;
      child.kill("SIGKILL");
      finish({ stdout, stderr, exitCode: null });
    }, TIMEOUT_MS);

    child.stdout.setEncoding("utf8").on("data", (chunk: string) => {
      stdout += chunk;
    });
    child.stderr.setEncoding("utf8").on("data", (chunk: string) => {
      stderr += chunk;
    });

    child.on("error", (error) => {
      finish({ stdout, stderr: stderr + error.message, exitCode: null });
    });
    child.on("close", (exitCode) => {
      finish({ stdout, stderr, exitCode });
    });
  });
}

export default Plugin.define({
  id: "sloperator.run-slop",
  setup: async (ctx) => {
    const projectRoot = ctx.location.project.canonical;

    await ctx.tool.transform((tools) => {
      tools.add({
        name: "run_slop",
        description:
          "Run a SlopLang (.slop) program with Sloperator. Accepts a file path, " +
          "resolved against the project root when relative, and returns stdout, " +
          "stderr, and the process exit code as JSON.",
        input: {
          type: "object",
          properties: {
            path: {
              type: "string",
              description: "Path to the .slop file to run, relative to the project root or absolute.",
            },
          },
          required: ["path"],
          additionalProperties: false,
        },
        options: { codemode: false },
        execute: async (input) => {
          const { path } = input as { path: string };
          const result = await runSlop(projectRoot, resolve(projectRoot, path));
          return { content: JSON.stringify(result) };
        },
      });
    });

    await ctx.tool.transform((tools) => {
      tools.update("run_slop", (tool) => {
        tool.description +=
          "\n\nUse this tool to run individual .slop" +
          " examples when checking language behavior. Use the test suite for regression testing.";
      });
    });
  },
});
