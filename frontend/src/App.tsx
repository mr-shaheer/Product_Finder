import { BrowserRouter, Routes, Route } from "react-router-dom";
import { ApiKeyProvider } from "./context/ApiKeyContext";
import { SearchProvider } from "./context/SearchContext";
import { AppLayout } from "./components/AppLayout";
import Home from "./pages/Home";
import Results from "./pages/Results";
import ProductDetails from "./pages/ProductDetails";
import Compare from "./pages/Compare";
import ContentPage from "./pages/ContentPage";

export default function App() {
  return (
    <BrowserRouter>
      <ApiKeyProvider>
        <SearchProvider>
          <Routes>
            <Route element={<AppLayout />}>
              <Route index element={<Home />} />
              <Route path="results" element={<Results />} />
              <Route path="product/:id" element={<ProductDetails />} />
              <Route path="compare" element={<Compare />} />
              <Route path=":slug" element={<ContentPage />} />
            </Route>
          </Routes>
        </SearchProvider>
      </ApiKeyProvider>
    </BrowserRouter>
  );
}