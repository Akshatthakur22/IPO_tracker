# IPO Tracker Frontend

A modern, responsive frontend for the IPO Data Management System. Built with Next.js 14, Tailwind CSS, and NextAuth.js.

## Features

- **Real-time IPO Data**: Live data from your backend scraper system
- **Google Authentication**: Secure sign-in with Google OAuth
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Advanced Filtering**: Search and filter IPOs by status, name, and more
- **Clean UI**: Modern, intuitive interface with smooth animations
- **Fast Performance**: Optimized for speed with Next.js 14

## Quick Start

### 1. Install Dependencies
```bash
npm install
```

### 2. Environment Setup
Create a `.env.local` file in the root directory:

```env
# NextAuth Configuration
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your-nextauth-secret-here

# Google OAuth
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Backend API
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

### 3. Start Development Server
```bash
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000) to see the application.

## Backend Integration

This frontend is fully integrated with your IPO Data Management System backend:

- **Data Source**: Fetches real IPO data from your scraper system
- **API Endpoints**: Connects to `/api/ipos` and `/api/stats` endpoints
- **Real-time Updates**: Data refreshes every 5 minutes
- **Error Handling**: Graceful fallbacks when backend is unavailable

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── components/    # React components
│   │   ├── globals.css    # Global styles
│   │   ├── layout.js      # Root layout
│   │   ├── page.js        # Landing page
│   │   └── app/           # Main app pages
│   ├── lib/               # Utility functions
│   └── styles/            # Additional styles
├── public/                # Static assets
├── package.json
├── tailwind.config.js
└── next.config.js
```

## Key Components

- **IPOGrid**: Displays IPO cards with real data
- **StatsOverview**: Shows IPO statistics and counts
- **AuthButton**: Google sign-in/sign-out functionality
- **API Routes**: Connect to your backend system

## Styling

Built with Tailwind CSS for rapid development and consistent design:

- **Color Scheme**: Primary blue with success, warning, and danger variants
- **Responsive**: Mobile-first design approach
- **Animations**: Smooth transitions and hover effects
- **Components**: Reusable button, card, and input styles

## Authentication

Uses NextAuth.js with Google OAuth:

- **Secure**: JWT-based sessions
- **Persistent**: 30-day session duration
- **User-friendly**: One-click Google sign-in
- **Protected Routes**: Automatic redirect for unauthenticated users

## Performance

- **Static Generation**: Pre-built pages for better performance
- **Image Optimization**: Next.js automatic image optimization
- **Code Splitting**: Automatic code splitting for faster loads
- **Caching**: API responses cached for 5 minutes

## Development

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

### Backend Requirements

Make sure your backend is running on `http://localhost:8000` with these endpoints:

- `GET /api/ipos` - IPO data
- `GET /api/stats` - Statistics (optional)

## Deployment

### Vercel (Recommended)
1. Connect your GitHub repository
2. Add environment variables
3. Deploy automatically

### Other Platforms
1. Build the project: `npm run build`
2. Start the server: `npm run start`
3. Configure environment variables

## Support

For issues or questions:
1. Check the backend is running and accessible
2. Verify environment variables are set correctly
3. Check browser console for errors
4. Review the API integration in `/src/app/api/`

---

**Built with ❤️ for IPO tracking and investment analysis.**
