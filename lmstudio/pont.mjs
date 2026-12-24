// Bridge to the LM Studio app: one JSON request per line on stdin, one JSON answer per line on stdout.
import { LMStudioClient } from "@lmstudio/sdk"; import readline from "node:readline";
// the SDK logs loading progress on stdout by default, which would corrupt the answers
const logger = { debug() {}, info() {}, warn: console.error, error: console.error };
const client = new LMStudioClient({ baseUrl: "ws://127.0.0.1:1234", logger }); let model;
const ops = {
  async list() { return (await client.system.listDownloadedModels("llm")).map(m => ({ key: m.modelKey, path: m.path, max: m.maxContextLength })); },
  async load({ key, ctx, cpu }) {
    const t = Date.now(); model = await client.llm.load(key, { identifier: "etude", config: { contextLength: ctx, gpu: { ratio: "max", numCpuExpertLayersRatio: cpu }, flashAttention: true, llamaKCacheQuantizationType: "q8_0", llamaVCacheQuantizationType: "q8_0", offloadKVCacheToGpu: true, tryMmap: false, keepModelInMemory: false, lazyMode: "on", maxParallelPredictions: 1 } });
    return { s: (Date.now() - t) / 1000, ctx: await model.getContextLength(), conf: await model.getLoadConfig() }; },
  async unload() { model = undefined; for (const m of await client.llm.listLoaded()) if (m.identifier === "etude") await m.unload(); return {}; }, // also clears a model left by a crash
  async tokens({ text }) { return { n: await model.countTokens(text) }; },
  async ask({ msgs, max, policy }) {
    const t = Date.now(), r = await model.respond(msgs, { maxTokens: max, temperature: .6, topPSampling: .95, topKSampling: 20, contextOverflowPolicy: policy }), s = r.stats;
    return { answer: r.nonReasoningContent, think: r.reasoningContent, fin: s.stopReason, tok: s.predictedTokensCount, ptok: s.promptTokensCount, tps: s.tokensPerSecond, ttft: s.timeToFirstTokenSec, s: (Date.now() - t) / 1000 }; } };
for await (const l of readline.createInterface({ input: process.stdin })) {
  const q = JSON.parse(l); let o; try { o = await ops[q.op](q); } catch (e) { o = { error: String(e?.message ?? e).slice(0, 1500) }; }
  process.stdout.write(JSON.stringify(o) + "\n");
}
process.exit(0);
