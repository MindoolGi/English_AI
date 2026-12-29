/** An error with a message that can be shown to the user. */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;

  constructor(status: number, code: string, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

const NETWORK_MESSAGE = "서버에 연결할 수 없어요. 잠시 후 다시 시도해 주세요.";
const UNKNOWN_MESSAGE = "문제가 생겼어요. 잠시 후 다시 시도해 주세요.";

function readError(body: unknown): { code: string; message: string } {
  if (typeof body === "object" && body !== null && "error" in body) {
    const { error } = body;
    if (
      typeof error === "object" &&
      error !== null &&
      "code" in error &&
      "message_ko" in error &&
      typeof error.code === "string" &&
      typeof error.message_ko === "string"
    ) {
      return { code: error.code, message: error.message_ko };
    }
  }
  return { code: "unknown", message: UNKNOWN_MESSAGE };
}

export async function getJson(path: string, signal?: AbortSignal): Promise<unknown> {
  let response: Response;
  try {
    response = await fetch(path, { signal, headers: { Accept: "application/json" } });
  } catch (cause) {
    if (signal?.aborted) throw cause;
    throw new ApiError(0, "network", NETWORK_MESSAGE);
  }

  // A proxy can answer with HTML, so a body that is not JSON is expected here.
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const { code, message } = readError(body);
    throw new ApiError(response.status, code, message);
  }
  return body;
}
