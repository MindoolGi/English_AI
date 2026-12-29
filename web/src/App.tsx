import { Link, NavLink, Route, Routes } from "react-router";
import { releasedAreas } from "./areas";
import { ServerStatus } from "./ServerStatus";

function Home() {
  return (
    <>
      <h1>영어를 조금씩, 꾸준히</h1>
      <p className="lead">검수된 문제로 연습하고, 틀린 내용을 다시 복습하세요.</p>
      {releasedAreas().length === 0 && <p>첫 학습 영역을 준비하고 있어요.</p>}
      <ServerStatus />
    </>
  );
}

function NotFound() {
  return (
    <>
      <h1>페이지를 찾을 수 없어요</h1>
      <p>
        <Link to="/">홈으로 가기</Link>
      </p>
    </>
  );
}

export function App() {
  return (
    <>
      <a className="skip-link" href="#main">
        본문으로 건너뛰기
      </a>
      <header>
        <Link className="brand" to="/">
          English AI
        </Link>
        <nav aria-label="주요 메뉴">
          <NavLink to="/" end>
            홈
          </NavLink>
          {releasedAreas().map((area) => (
            <NavLink key={area.path} to={area.path}>
              {area.name}
            </NavLink>
          ))}
        </nav>
      </header>
      <main id="main" tabIndex={-1}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </>
  );
}
