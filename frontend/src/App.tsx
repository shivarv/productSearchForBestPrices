import { BrowserRouter, Route, Routes } from "react-router-dom";
import { DemoBanner } from "./components/layout/DemoBanner/DemoBanner";
import { Header } from "./components/layout/Header/Header";
import { NotificationsProvider } from "./hooks/NotificationsContext";
import { NotificationsPage } from "./pages/NotificationsPage";
import { SearchPage } from "./pages/SearchPage";
import { WatchlistPage } from "./pages/WatchlistPage";

export default function App() {
  return (
    <BrowserRouter>
      <NotificationsProvider>
        <Header />
        <DemoBanner />
        <Routes>
          <Route path="/" element={<SearchPage />} />
          <Route path="/watchlist" element={<WatchlistPage />} />
          <Route path="/notifications" element={<NotificationsPage />} />
        </Routes>
      </NotificationsProvider>
    </BrowserRouter>
  );
}
