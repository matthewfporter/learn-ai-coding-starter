import { spawn } from "node:child_process";
import { readdir } from "node:fs/promises";
import { join } from "node:path";
import { Plugin } from "@opencode/plugin";

interface ExampleRun {
  stdout: string;
  exitCode: number | null;
}

interface ExampleOutput {
  name: string;
  exitCode: number | null;
  firstLine: string;
}

const TIMEOUT_MS = 60_000;

function runExample(cwd: string, filePath: string): Promise<ExampleRun> {
  return new Promise((done) => {
    const child = spawn("uv", ["run", "--no-active", "sloperator.py", filePath], {
      cwd,
      env: process.env,
    });

    let stdout = "";
    let settled = false;

    const finish = (result: ExampleRun) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      done(result);
    };

    const timer = setTimeout(() => {
      child.kill("SIGKILL");
      finish({ stdout, exitCode: null });
    }, TIMEOUT_MS);

    child.stdout.setEncoding("utf8").on("data", (chunk: string) => {
      stdout += chunk;
    });

    child.on("error", () => finish({ stdout, exitCode: null }));
    child.on("close", (exitCode) => finish({ stdout, exitCode }));
  });
}

function firstLine(stdout: string): string {
  return stdout.split(/\r?\n/, 1)[0] ?? "";
}

export default Plugin.define({
  id: "sloperator.example-outputs",
  setup: async (ctx) => {
    const projectRoot = ctx.location.project.canonical;

    await ctx.tool.transform((tools) => {
      tools.add({
        name: "example_outputs",
        description:
          "Run every examples/*.slop file with Sloperator and return an examples array. " +
          "Each entry has the file name, its exit code, and the first line of its output.",
        input: {
          type: "object",
          properties: {},
          additionalProperties: false,
        },
        options: { codemode: false },
        execute: async () => {
          const examplesDir = join(projectRoot, "examples");
          const names = (await readdir(examplesDir))
            .filter((name) => name.endsWith(".slop"))
            .sort();

          const examples: ExampleOutput[] = await Promise.all(
            names.map(async (name) => {
              const result = await runExample(projectRoot, join(examplesDir, name));
              return {
                name,
                exitCode: result.exitCode,
                firstLine: firstLine(result.stdout),
              };
            }),
          );

          return { content: JSON.stringify({ examples }) };
        },
      });
    });
  },
});
