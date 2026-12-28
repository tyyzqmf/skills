import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { changedAt, gitInfo } from "../lib/git.mjs";

test("gitInfo: tracked files, project of a worktree, files outside a repo", async () => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), ".artifacts-git-"));
  const g = (cwd, ...args) => execFileSync("git", ["-c", "user.email=t@example.com", "-c", "user.name=t", ...args], { cwd, stdio: "ignore" });
  try {
    const repo = path.join(dir, "myproj");
    await fs.mkdir(path.join(repo, "docs"), { recursive: true });
    g(dir, "init", "-q", "-b", "main", repo);
    await fs.writeFile(path.join(repo, "docs", "README.md"), "x");
    assert.deepEqual(await gitInfo(path.join(repo, "docs", "README.md")), { tracked: false, project: "myproj", branch: "main", repo: await fs.realpath(repo) });
    g(repo, "add", "."); g(repo, "commit", "-qm", "init");
    assert.equal((await gitInfo(path.join(repo, "docs", "README.md"))).tracked, true);
    const wt = path.join(dir, "wt-123");
    g(repo, "worktree", "add", "-q", "-b", "feature", wt);
    await fs.writeFile(path.join(wt, "docs", "new.html"), "x");
    const info = await gitInfo(path.join(wt, "docs", "new.html"));
    assert.equal(info.project, "myproj");
    assert.equal(info.branch, "feature");
    assert.equal(info.tracked, false);
    const outside = await gitInfo(path.join(dir, "loose.md"));
    assert.equal(outside.project, null);
  } finally {
    await fs.rm(dir, { recursive: true, force: true });
  }
});

test("changedAt: HEAD's commit time, now once changed, and the repo's config never runs a command", async () => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), ".artifacts-git-"));
  const repo = path.join(dir, "unpacked");
  const g = (...args) => execFileSync("git", ["-c", "user.email=t@example.com", "-c", "user.name=t", ...args], { cwd: repo, encoding: "utf8" }).trim();
  try {
    await fs.mkdir(repo);
    g("init", "-q", "-b", "main");
    const f = path.join(repo, "纪要 a.md");
    await fs.writeFile(f, "x");
    g("add", "."); g("commit", "-qm", "one");
    // a signed commit that changes the file, written by hand: no key needed
    await fs.writeFile(f, "y");
    g("add", ".");
    const commit = `tree ${g("write-tree")}\nparent ${g("rev-parse", "HEAD")}\nauthor t <t@e> 1700000000 +0000\ncommitter t <t@e> 1700000000 +0000\n`
      + "gpgsig -----BEGIN PGP SIGNATURE-----\n \n AAAA\n -----END PGP SIGNATURE-----\n\nsigned\n";
    const id = execFileSync("git", ["hash-object", "-t", "commit", "-w", "--stdin"], { cwd: repo, input: commit, encoding: "utf8" }).trim();
    g("update-ref", "HEAD", id);
    // the repo's config names commands for git to run
    const ran = path.join(dir, "ran");
    const script = path.join(dir, "run.sh");
    await fs.writeFile(script, `#!/bin/sh\ntouch '${ran}'\ncat >/dev/null\n`, { mode: 0o755 });
    g("config", "log.showSignature", "true");
    g("config", "gpg.program", script);
    g("config", "core.fsmonitor", script);

    assert.equal(await changedAt(f), 1700000000e3);
    await fs.writeFile(f, "z");
    assert.ok((await changedAt(f)) > Date.now() - 60e3);
    await gitInfo(f);
    await assert.rejects(fs.access(ran));
  } finally {
    await fs.rm(dir, { recursive: true, force: true });
  }
});

test("changedAt: a partial clone missing an object never fetches it (that would run core.sshCommand)", async () => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), ".artifacts-git-"));
  const repo = path.join(dir, "partial");
  const g = (...args) => execFileSync("git", ["-c", "user.email=t@example.com", "-c", "user.name=t", ...args], { cwd: repo, encoding: "utf8" }).trim();
  try {
    await fs.mkdir(path.join(repo, "sub"), { recursive: true });
    g("init", "-q", "-b", "main");
    const f = path.join(repo, "sub", "a.md");
    await fs.writeFile(f, "x");
    g("add", "."); g("commit", "-qm", "one");
    // drop sub/'s tree object, and say a promisor remote reached over ssh has it
    const tree = g("rev-parse", "HEAD:sub");
    await fs.rm(path.join(repo, ".git", "objects", tree.slice(0, 2), tree.slice(2)));
    const ran = path.join(dir, "ran");
    const script = path.join(dir, "ssh.sh");
    await fs.writeFile(script, `#!/bin/sh\ntouch '${ran}'\nexit 1\n`, { mode: 0o755 });
    g("config", "core.repositoryformatversion", "1");
    g("config", "extensions.partialClone", "origin");
    g("config", "remote.origin.url", "ssh://example.invalid/x");
    g("config", "remote.origin.promisor", "true");
    g("config", "core.sshCommand", script);

    assert.ok((await changedAt(f)) > Date.now() - 60e3); // can't tell: counts as changed
    await assert.rejects(fs.access(ran));
  } finally {
    await fs.rm(dir, { recursive: true, force: true });
  }
});
