// Git facts about a file: is it tracked, and which project/branch it belongs to; which tracked files are archived.
import { execFile } from "node:child_process";
import { createHash } from "node:crypto";
import { createReadStream } from "node:fs";
import fs from "node:fs/promises";
import path from "node:path";
import { promisify } from "node:util";

const run = promisify(execFile);

async function git(dir, args) {
  try {
    // Any repo under the roots may be one an agent unpacked; its config mustn't run commands: an
    // fsmonitor hook, a gpg.program that log.showSignature calls for a signed commit, or the
    // core.sshCommand a partial clone runs to fetch an object it lacks (no transport at all, then).
    const { stdout } = await run("git", ["-c", "core.fsmonitor=false", "-c", "log.showSignature=false", "-c", "protocol.allow=never", "-C", dir, ...args],
      { maxBuffer: 1 << 20, env: { ...process.env, GIT_NO_LAZY_FETCH: "1" } });
    return { ok: true, out: stdout.trim() };
  } catch (e) {
    if (e.code === "ENOENT") throw new Error("git is not installed");
    return { ok: false, out: "" };
  }
}

/** {tracked, project, branch, repo}; project is null outside a repository. */
export async function gitInfo(absPath) {
  const dir = path.dirname(absPath);
  const top = await git(dir, ["rev-parse", "--show-toplevel", "--git-common-dir"]);
  if (!top.ok) return { tracked: false, project: null, branch: null, repo: null };
  const [repo, commonDir] = top.out.split("\n");
  const branch = (await git(dir, ["symbolic-ref", "--short", "-q", "HEAD"])).out || null;
  // A worktree's common dir is <main repo>/.git (or <name>.git for a bare repo); name the project after it.
  const common = path.resolve(dir, commonDir); // relative to the directory git ran in
  const project = path.basename(common) === ".git" ? path.basename(path.dirname(common)) : path.basename(common).replace(/\.git$/, "");
  const tracked = (await git(dir, ["ls-files", "--error-unmatch", "--", `:(literal)${absPath}`])).ok;
  return { tracked, project, branch, repo };
}

// A repo's notes for its readers and agents: edited all the time, never what a session delivers.
const REPO_NOTES = new Set(["readme.md", "agents.md", "claude.md", "skill.md"]);
// Commit times are whole seconds, and the clocks of the session log and git may differ a little.
const SLACK_MS = 5000;

/**
 * When a tracked file last changed: now when it differs from HEAD, else its last commit's time (the
 * committer's, so a rebase in the session counts as a change). The file's blob id is hashed here, not
 * by `git status` or `hash-object`: those run what the repo's own config names (fsmonitor, clean
 * filters), and a repo under the roots may be one an agent unpacked. Without the filters, a git-lfs or
 * eol=crlf file always differs from HEAD and counts as changed: archived, never missed.
 */
export async function changedAt(absPath) {
  const dir = path.dirname(absPath);
  const head = (await git(dir, ["rev-parse", "-q", "--verify", `HEAD:./${path.basename(absPath)}`])).out;
  const { size } = await fs.lstat(absPath);
  const hash = createHash(head.length === 64 ? "sha256" : "sha1").update(`blob ${size}\0`);
  for await (const chunk of createReadStream(absPath)) hash.update(chunk); // up to 500 MB: streamed
  if (hash.digest("hex") !== head) return Date.now();
  const t = Number((await git(dir, ["log", "--no-show-signature", "-1", "--format=%ct", "--", `:(literal)${absPath}`])).out);
  return t ? t * 1000 : -Infinity;
}

/**
 * Why a file git tracks isn't archived, or null when it is. A session that commits what it makes
 * commits it within a minute of writing it, so a tracked file is archived like any other, except a
 * repo's notes, and a new file an agent only named whose content is older than the session that
 * named it: a new worktree writes every tracked file afresh, and a reply citing one doesn't make it
 * an output. told is the Told record that let a new file in (Told.which), null for a file archived
 * before or one an archived page shows.
 */
export async function trackedSkip(absPath, told) {
  if (REPO_NOTES.has(path.basename(absPath).toLowerCase())) return "skip: a repo's notes, tracked by git";
  if (!told || told.wrote) return null;
  if ((await changedAt(absPath)) >= told.since - SLACK_MS) return null;
  return "skip: tracked by git, unchanged since before the session that named it";
}
