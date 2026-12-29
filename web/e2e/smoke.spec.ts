import { expect, test } from "@playwright/test";

test("the home page works and stays on its own site", async ({ page, baseURL }) => {
  const outside: string[] = [];
  const problems: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (url.protocol.startsWith("http") && url.origin !== new URL(baseURL ?? "").origin) {
      outside.push(request.url());
    }
  });
  // CSP violations show up as console errors.
  page.on("console", (message) => {
    if (message.type() === "error") problems.push(message.text());
  });
  page.on("pageerror", (error) => problems.push(error.message));

  await page.goto("/");
  await expect(page.getByText("서버와 DB가 정상이에요.")).toBeVisible();
  expect(outside, "COM-05").toEqual([]);
  expect(problems).toEqual([]);
});

test("COM-01: nothing overflows sideways", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBe(0);
});

test("unknown addresses open directly and lead home", async ({ page }) => {
  await page.goto("/nope");
  await expect(page.getByRole("heading", { name: "페이지를 찾을 수 없어요" })).toBeVisible();
  await page.getByRole("link", { name: "홈으로 가기" }).click();
  await expect(page).toHaveURL("/");
});

test("A11Y-01: the keyboard reaches the skip link first", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "본문으로 건너뛰기" })).toBeFocused();
});
