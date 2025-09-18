import NextAuth from 'next-auth';
import GoogleProvider from 'next-auth/providers/google';

const handler = NextAuth({
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID || 'demo-client-id',
      clientSecret: process.env.GOOGLE_CLIENT_SECRET || 'demo-client-secret',
      authorization: {
        params: {
          prompt: "consent",
          access_type: "offline",
          response_type: "code"
        }
      }
    }),
  ],
  session: {
    strategy: 'jwt',
    maxAge: 30 * 24 * 60 * 60, // 30 days
  },
  callbacks: {
    async signIn({ user, account, profile }) {
      // Allow all Google sign-ins
      return true;
    },
    async session({ session, token }) {
      if (token) {
        session.user.id = token.sub;
        session.user.role = token.role || 'user';
      }
      return session;
    },
    async jwt({ token, user, account }) {
      if (user) {
        token.sub = user.id;
        token.role = 'user';
      }
      return token;
    },
    async redirect({ url, baseUrl }) {
      // Redirect to app after sign-in
      if (url.startsWith(baseUrl)) {
        return `${baseUrl}/app`;
      }
      return baseUrl;
    },
  },
  pages: {
    signIn: '/',
    error: '/',
  },
  debug: false,
});

export { handler as GET, handler as POST };
