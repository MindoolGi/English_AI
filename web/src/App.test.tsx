import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { expect, test, vi } from "vitest";
import { App } from "./App";
import { releasedAreas } from "./areas";

const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

const open = (path: string) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );

test("shows that the server is ready", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, { status: "ok" })));
  open("/");
  expect(await screen.findByText("서버와 DB가 정상이에요.")).toBeTruthy();
});

test("shows the server's message and recovers after a retry", async () => {
  const fetch = vi
    .fn()
    .mockResolvedValueOnce(
      json(503, { error: { code: "unavailable", message_ko: "잠시 사용할 수 없어요." } }),
    )
    .mockResolvedValueOnce(json(200, { status: "ok" }));
  vi.stubGlobal("fetch", fetch);
  open("/");

  expect(await screen.findByText("잠시 사용할 수 없어요.")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "다시 시도" }));
  expect(await screen.findByText("서버와 DB가 정상이에요.")).toBeTruthy();
});

test("explains a lost connection", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
  open("/");
  expect(await screen.findByText(/서버에 연결할 수 없어요/)).toBeTruthy();
});

test("handles an error page that is not JSON", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("<html>", { status: 502 })));
  open("/");
  expect(await screen.findByText(/문제가 생겼어요/)).toBeTruthy();
});

test("shows a page for unknown addresses", () => {
  open("/nope");
  expect(screen.getByRole("heading", { name: "페이지를 찾을 수 없어요" })).toBeTruthy();
});

test("COM-01: only released areas are listed", () => {
  const all = [
    { path: "/a", name: "A", released: true },
    { path: "/b", name: "B", released: false },
  ];
  expect(releasedAreas(all).map((area) => area.name)).toEqual(["A"]);
});
