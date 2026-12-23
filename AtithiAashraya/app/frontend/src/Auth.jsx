import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import api, { HOME, errorMessage, saveSession } from "./api";
import "./auth.css";

function Layout({ title, text, nav, heading, intro, children }) {
  return (
    <>
      <header className="nav">
        <Link to="/" className="brand">
          <img src="/logo.png" alt="" width="38" height="38" />
          <span>Atithi Aashraya<small>STAY NEPAL</small></span>
        </Link>
        <Link to="/">Home</Link>
        <Link to="/">Hotels</Link>
        <Link to="/">About</Link>
        <Link to="/">Contact</Link>
        {nav}
      </header>

      <main className="card">
        <aside>
          <strong className="logo">
            <img src="/logo.png" alt="" width="46" height="46" />
            Atithi Aashraya
          </strong>
          <div>
            <p className="tag">ATITHI DEVO BHAVA</p>
            <h2>{title}</h2>
            <p>{text}</p>
            <div className="chips">
              <span>Pokhara</span><span>Kathmandu</span><span>Chitwan</span>
            </div>
          </div>
          <small>Hotels across Nepal. Prices in NPR. Secure sign-in.</small>
        </aside>

        <section>
          <h1>{heading}</h1>
          <p className="muted">{intro}</p>
          {children}
        </section>
      </main>
    </>
  );
}

function Field({ label, ...props }) {
  return <label className="field">{label}<input required {...props} /></label>;
}

export function Login() {
  const [show, setShow] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const message = useLocation().state?.message;

  async function handleSubmit(e) {
    e.preventDefault();
    const { email, password, remember } = Object.fromEntries(new FormData(e.target));
    setError("");
    try {
      const { data } = await api.post("/login/", { email, password });
      saveSession(data, Boolean(remember));
      navigate(HOME[data.user.role], { replace: true });
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <Layout
      title="Welcome back to your stay"
      text="Sign in to view your bookings, change your dates and see your invoices."
      nav={<Link to="/register" className="solid">Register</Link>}
      heading="Welcome back"
      intro="Sign in to manage your bookings, dates and invoices."
    >
      <form onSubmit={handleSubmit}>
        <Field label="Email address" name="email" type="email" />
        <div className="password">
          <Field label="Password" name="password" type={show ? "text" : "password"} />
          <button type="button" onClick={() => setShow(!show)}>
            {show ? "Hide" : "Show"}
          </button>
        </div>
        <div className="between">
          <label><input type="checkbox" name="remember" /> Keep me signed in</label>
          <Link to="/login">Forgot password?</Link>
        </div>
        {message && !error && <p role="status">{message}</p>}
        {error && <p className="error" role="alert">{error}</p>}
        <button className="primary">Login</button>
        <p className="switch">
          New to Atithi Aashraya? <Link to="/register">Create an account</Link>
        </p>
      </form>
    </Layout>
  );
}

export function Register() {
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    const form = e.target;
    const data = Object.fromEntries(new FormData(form));
    setSuccess("");
    if (data.password !== data.confirm_password) return setError("Passwords do not match.");
    setError("");
    try {
      await api.post("/register/", data);
      form.reset();
      setSuccess("Account registered successfully.");
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <Layout
      title="Book your next stay in Nepal"
      text="Create an account once, then find a hotel, pick your room and book online or pay at the hotel."
      nav={<Link to="/login" className="solid">Login</Link>}
      heading="Create your account"
      intro="One account for every stay in Nepal. It takes about a minute."
    >
      <form onSubmit={handleSubmit}>
        <Field label="Full name" name="full_name" placeholder="Pranisha KC" />
        <Field label="Email address" name="email" type="email" placeholder="you@example.com" />
        <Field label="Phone number" name="phone_number" type="tel" placeholder="+977 98XX XXX XXX" />
        <div className="two">
          <Field label="Password" name="password" type="password" minLength={8} placeholder="Min. 8 characters" />
          <Field label="Confirm password" name="confirm_password" type="password" placeholder="Repeat password" />
        </div>
        <label className="terms">
          <input type="checkbox" required /> I agree to the Atithi Aashraya terms of service and the hotel cancellation policy.
        </label>
        {error && <p className="error" role="alert">{error}</p>}
        {success && (
          <p role="status" style={{ color: "#067647" }}>
            {success} <Link to="/login">Login now</Link>
          </p>
        )}
        <button className="primary">Register</button>
        <p className="switch">
          Already have an account? <Link to="/login">Login</Link>
        </p>
      </form>
    </Layout>
  );
}