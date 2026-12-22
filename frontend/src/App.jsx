import { BrowserRouter, Routes, Route } from "react-router-dom";
import ProtectedRoute from "./ProtectedRoute";
import { Login, Register } from "./Auth";

const Page = ({ title }) => <h1>{title}</h1>;

const dashboards = [
  ["PLATFORM_OWNER", "/platform"],
  ["HOTEL_ADMIN", "/hotel-admin"],
  ["RECEPTIONIST", "/reception"],
  ["HOUSEKEEPING", "/housekeeping"],
];

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Page title="Home" />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        {dashboards.map(([role, path]) => (
          <Route key={role} element={<ProtectedRoute roles={[role]} />}>
            <Route path={path} element={<Page title={role} />} />
          </Route>
        ))}
      </Routes>
    </BrowserRouter>
  );
}