// `scripts/uygulama-tipleri.py` üretir, elle düzenlenmez.

export type Span = 
  | { t: string; b?: boolean; i?: boolean; code?: boolean; ar?: boolean; mark?: boolean }
  | { ref: number; id: string };

export type Ref = { n: number; id: string };

/** Etiketi sunucu yazar, üç tür karıştırılmaz. */
export type Translation = { by: "ai" | "vakif" | "publisher"; label: string; text: string; spans?: Span[]; ref?: string };

export type ListItem = { text: string; spans: Span[] };

export type PlaceRow = { ref: string; ids: string[]; why: string[]; verse?: string; closest?: string[]; read?: boolean };

export type PlaceList = { layer: string; title: string; summary: string; words: string[]; query: string; opens: "text" | "places"; total: number; rows: PlaceRow[] };

/** Tanınmayan blok `text` ile gösterilir. */
export type Block = 
  | { type: "paragraph"; text: string; spans: Span[] }
  | { type: "heading"; text: string; level: number; spans: Span[] }
  | { type: "list"; text: string; ordered: boolean; items: ListItem[] }
  | { type: "quote"; text: string; spans: Span[]; script: "quran" | "arabic" | "latin"; refs: Ref[]; verified?: boolean; layer?: "kuran" | "hadis" | "tefsir" | "risale" | "klasik"; translation?: Translation; publisher_translation?: boolean }
  | { type: "fold"; text: string; title: string; blocks: Block[] }
  | { type: "places"; text: string; title: string; lists: PlaceList[]; note?: string }
  | { type: "divider"; text: string };

export type Source = { n: number; id: string; layer: "kuran" | "hadis" | "tefsir" | "risale" | "klasik"; header: string; label: string; verified: boolean; source_name?: string; publisher_translation?: boolean };

/** Saklanmayan konuşmanın turu. Uygulama içine bakmaz, olduğu gibi geri gönderir. */
export type Turn = { seal: string; sig: string; a: string; r: unknown[] };

export type Answer = { v: 1; lang: string; blocks: Block[]; sources: Source[]; mode: string; steps: string[]; corrected: boolean; credit?: string; remaining?: number; conversation?: string; n?: number; turn?: Turn };

export type Note = { label: string; text: string; commentary: boolean; target: boolean };

export type Sentence = { id: string | null; text: string; script: "quran" | "arabic" | "latin"; target: boolean; translatable: boolean; paragraph?: string; heading?: string; spans?: Span[]; refs?: string[]; notes?: Note[]; translation?: Translation };

export type Passage = { ref: string; layer: "kuran" | "hadis" | "tefsir" | "risale" | "klasik"; sentences: Sentence[]; more_before: boolean; more_after: boolean; note?: string; published?: { id: string; ref: string } };

export type Error = { error: { code: "signed_out" | "invalid" | "not_found" | "busy" | "quota" | "guest_quota" | "budget" | "limit" | "refused" | "upgrade" | "exists" | "missing" | "too_soon" | "mail" | "wrong_password" | "server"; message: string } };

export type EventJob = { id: string; question: string; conversation: string | null; mode: string };

export type EventStatus = { text: string; step: boolean };

/** i'nci bloğun son hâli; count: o anki blok sayısı, fazlası silinir. */
export type EventBlock = { i: number; count: number; block: Block };

/** Yazılanlar silinir. */
export type EventReset = {  };

export type EventError = { code: string; message: string };
