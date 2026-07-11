import { NextRequest, NextResponse } from "next/server";
import { SystemRole, ROUTE_SECURITY } from "./lib/constants/navigation";

const PUBLIC_ROUTES = ["/login", "/register", "/forgot_password", "/reset_password"];

export function middleware(request: NextRequest) {
  const token = request.cookies.get("access_token")?.value;
  const { pathname } = request.nextUrl;

  const isPublicRoute = PUBLIC_ROUTES.some((route) => pathname.startsWith(route));

  if (isPublicRoute) {
    if (token) {
      // 💡 Option A: Auto-Dashboard Routing
      // If a user has a valid active session, prevent them from accessing the login page manually.
      // Send them straight back to the core operational application space.
      console.log("Middleware: Authenticated identity hitting public space. Re-routing to Dashboard base...");
      return NextResponse.redirect(new URL("/", request.url));

      /* 
      // 💡 Option B: Strict Session Purge (If prefer to force a reset instead)
      const clearResponse = NextResponse.next();
      clearResponse.cookies.set("access_token", "", COOKIE_OPTIONS);
      clearResponse.cookies.set("refresh_token", "", COOKIE_OPTIONS);
      return clearResponse;
      */
    }
    return NextResponse.next();
  }

  try {
    if (!token) {
      console.warn("Middleware: Protected route requested without token. Blocking ingress.");
      return NextResponse.redirect(new URL("/login", request.url));
    }
    
    const tokenSections = token.split(".");
    if (tokenSections.length !== 3) {
      throw new Error("Malformed JWT string pattern.");
    }
    const decodedPayload = JSON.parse(atob(tokenSections[1]));
    const userRole = decodedPayload.role as SystemRole;

    const matchedRule = ROUTE_SECURITY.find((rule) => pathname.startsWith(rule.link));

    if (matchedRule) {
      const hasClearance = matchedRule.roles.includes(userRole);
      
      if (!hasClearance) {
        console.warn(`[MIDDLEWARE SECURITY BLOCK] User with role [${userRole}] intercepted attempting to access [${pathname}]`);
        return NextResponse.redirect(new URL("/", request.url));
      }
    }

    return NextResponse.next();
  } catch (err) {
    console.error("Middleware processing runtime validation failure, purging token:", err);
    const response = NextResponse.redirect(new URL("/login", request.url));
    response.cookies.set("access_token", "", { path: "/", maxAge: 0, expires: new Date(0) });
    return response;
  }
}

export const config = {
  matcher: [
    "/((?!api|_next|static|favicon.ico).*)",
  ],
};