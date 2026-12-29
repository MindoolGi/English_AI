import { useEffect, useState } from "react";
import { ApiError, getJson } from "./api";

type Status = { kind: "loading" } | { kind: "ok" } | { kind: "error"; message: string };

export function ServerStatus() {
  const [status, setStatus] = useState<Status>({ kind: "loading" });
  const [attempt, setAttempt] = useState(0);

  // biome-ignore lint/correctness/useExhaustiveDependencies: a new attempt runs the check again
  useEffect(() => {
    const controller = new AbortController();
    setStatus({ kind: "loading" });
    getJson("/api/health/ready", controller.signal)
      .then(() => setStatus({ kind: "ok" }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        const message = error instanceof ApiError ? error.message : "문제가 생겼어요.";
        setStatus({ kind: "error", message });
      });
    return () => controller.abort();
  }, [attempt]);

  return (
    <div className="status" role="status">
      {status.kind === "loading" && <p>서버 상태를 확인하고 있어요…</p>}
      {status.kind === "ok" && <p>서버와 DB가 정상이에요.</p>}
      {status.kind === "error" && (
        <>
          <p>{status.message}</p>
          <button type="button" onClick={() => setAttempt((n) => n + 1)}>
            다시 시도
          </button>
        </>
      )}
    </div>
  );
}
