export type Area = {
  path: string;
  name: string;
  released: boolean;
};

/** Set `released` to true when the area ships. Hidden areas have no tab or page (COM-01). */
export const areas: readonly Area[] = [
  { path: "/grammar", name: "문법", released: false },
  { path: "/vocabulary", name: "단어", released: false },
  { path: "/reading", name: "독해", released: false },
  { path: "/conversation", name: "회화", released: false },
  { path: "/writing", name: "쓰기", released: false },
];

export const releasedAreas = (all: readonly Area[] = areas): Area[] =>
  all.filter((area) => area.released);
