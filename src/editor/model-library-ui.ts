import { LIBRARY_BASE, libraryGroups, type LibraryEntry, type LibraryIndex } from "./model-library";
import { base64Of } from "./models-editor";
import { fetchModel } from "../weapons/model-fetch";

// PROPS-01: the Model library dialog's body: a search box and a picture
// grid per group. The index and the files come from this site, never
// another host.

let index: Promise<LibraryEntry[]> | null = null;

/** The library's entries, fetched once. A failed fetch is not kept, so the
 *  next open tries again. */
export function libraryEntries(): Promise<LibraryEntry[]> {
  index ??= fetch(`${LIBRARY_BASE}index.json`)
    .then((r) => {
      if (!r.ok) throw new Error(`the library index answered ${r.status}`);
      return r.json() as Promise<LibraryIndex>;
    })
    .then((file) => file.entries)
    .catch((e: unknown) => {
      index = null;
      throw e;
    });
  return index;
}

/** The GLB of an entry, as base64 for a data: URL. The built site reads
 *  the gzipped copy the build writes beside it, as the blasters do. */
export async function libraryModelBase64(entry: LibraryEntry): Promise<string> {
  const bytes = await fetchModel(`${LIBRARY_BASE}${entry.id}.glb`, import.meta.env.PROD);
  return base64Of(new Uint8Array(bytes));
}

/** Fills the dialog body. pick is called with the entry chosen. */
export function buildLibrary(body: HTMLElement, entries: LibraryEntry[], pick: (entry: LibraryEntry) => void) {
  const search = document.createElement("input");
  search.type = "search";
  search.placeholder = `Search ${entries.length} models`;
  search.className = "asset-name";
  const note = document.createElement("p");
  note.className = "hint";
  note.textContent = "Pick a model to copy it into this level, then click in the view to place it.";
  const list = document.createElement("div");
  const draw = () => {
    list.replaceChildren();
    const groups = libraryGroups(entries, search.value);
    if (!groups.length) {
      const none = document.createElement("p");
      none.className = "hint";
      none.textContent = "No model matches.";
      list.append(none);
    }
    for (const [group, items] of groups) {
      const heading = document.createElement("h3");
      heading.textContent = group;
      const grid = document.createElement("div");
      grid.className = "asset-grid";
      for (const entry of items) {
        const cell = document.createElement("div");
        cell.className = "asset";
        const button = document.createElement("button");
        button.type = "button";
        button.className = "asset-pick";
        button.title = `${entry.label}: ${entry.size.join(" x ")} m`;
        const img = document.createElement("img");
        img.src = `${LIBRARY_BASE}thumbs/${entry.id}.png`;
        img.alt = entry.label;
        img.loading = "lazy";
        button.append(img);
        button.addEventListener("click", () => pick(entry));
        const label = document.createElement("span");
        label.textContent = entry.label;
        cell.append(button, label);
        grid.append(cell);
      }
      list.append(heading, grid);
    }
  };
  search.addEventListener("input", draw);
  draw();
  body.append(note, search, list);
  search.focus();
}
