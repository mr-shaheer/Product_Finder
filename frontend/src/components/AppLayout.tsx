import { useEffect, useState } from "react";
import { Outlet, useLocation } from "react-router-dom";
import { Header } from "./Header";
import { SearchBar } from "./SearchBar";
import { SiteFooter } from "./SiteFooter";
import { ApiKeyModal } from "./ApiKeyModel";
import { useSearch } from "../context/SearchContext";

/** Pages that only make sense after a search: hidden from Google, with the bottom search bar. */
function isToolPath(path: string) {
  return path === "/results" || path === "/compare" || path.startsWith("/product/");
}

export function AppLayout() {
  const location = useLocation();
  const { runSearch, status } = useSearch();
  const [value, setValue] = useState("");
  const isToolPage = isToolPath(location.pathname);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "auto" });
  }, [location.pathname]);

  function handleSubmit(q: string) {
    setValue("");
    void runSearch(q, { navigateOnResult: true });
  }

  return (
    <div className="flex min-h-screen flex-col">
      {isToolPage && (
        <>
          <title>Product Finder</title>
          <meta name="robots" content="noindex, follow" />
        </>
      )}

      <Header />

      <main className={`flex-1 ${isToolPage ? "pb-32 sm:pb-36" : ""}`}>
        <Outlet />
      </main>

      {!isToolPage && <SiteFooter />}

      {isToolPage && (
        <div className="fixed inset-x-0 bottom-0 z-20 border-t border-[var(--color-border)] bg-[var(--color-bg)]/95 px-4 pb-[max(1rem,env(safe-area-inset-bottom))] pt-3 backdrop-blur sm:px-6">
          <div className="mx-auto max-w-2xl">
            <SearchBar
              value={value}
              onChange={setValue}
              onSubmit={handleSubmit}
              loading={status === "loading"}
              placeholder="Search for another product..."
            />
          </div>
        </div>
      )}

      <ApiKeyModal />
    </div>
  );
}
