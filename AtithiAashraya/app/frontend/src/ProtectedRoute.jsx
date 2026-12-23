import { Navigate, Outlet } from "react-router-dom";
import { read } from "./api";

export default function ProtectedRoute({ roles }) {
  const token = read("access");
  const role = read("role");

  if (!token) return <Navigate to="/login" replace />;
  if (!roles.includes(role)) return <Navigate to="/" replace />;
  return <Outlet />;
}