import { NextRequest, NextResponse } from "next/server";
import { SystemRole, ROUTE_SECURITY } from "./lib/constants/navigation";

const PUBLIC_ROUTES = ["/login", "/register", "/forgot_password", "/reset_password"];

export function middleware(request: NextRequest) {
  const token = request.cookies.get("access_token")?.value;
  const { pathname } = request.nextUrl;
  console.log('pathname', pathname, { token: !!token });

  const isPublicRoute = PUBLIC_ROUTES.some((route) => pathname.startsWith(route));

  if (isPublicRoute) {
    if (token) {
      console.log("Middleware: Public gate hit with active token. Purging session cookies...");
      
      // 💡 Architectural Fix: Create the next response block
      const response = NextResponse.next();
      
      // 1. Force the client browser to drop the cookies instantly via Set-Cookie headers
      response.cookies.set("access_token", "", { path: "/", maxAge: 0, expires: new Date(0) });
      response.cookies.set("refresh_token", "", { path: "/", maxAge: 0, expires: new Date(0) });

      // 2. Clear the cookies from the request object headers as well. 
      // This stops downstream server components on the /login page from reading the stale token during this request cycle.
      request.cookies.delete("access_token");
      request.cookies.delete("refresh_token");
      
      // Sync request headers with the modified cookie state
      const modifiedResponse = NextResponse.next({
        request: {
          headers: request.headers,
        },
      });

      // Copy the deletion headers over to ensure they reach the browser
      modifiedResponse.cookies.set("access_token", "", { path: "/", maxAge: 0, expires: new Date(0) });
      modifiedResponse.cookies.set("refresh_token", "", { path: "/", maxAge: 0, expires: new Date(0) });

      return modifiedResponse;
    }
    return NextResponse.next();
  }

  try {
    if (!token) {
      console.log("Middleware: Protected route requested without token. Blocking ingress.");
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