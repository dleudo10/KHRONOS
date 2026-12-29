const ROOT = "v1/workflows";


export const ENDPOINTS = {
    list: `${ROOT}/`,
    summary: `${ROOT}/summary/`,
    update: (id: number) => `${ROOT}/${id}/`,
    details: (id: number) => `${ROOT}/${id}/details`,
    new_version: (id: number) => `${ROOT}/${id}/versions/`
} as const;
