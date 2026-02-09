---
name: frontend-skill
description: Build frontend interfaces including pages, components, layouts, and styling.
---

# Frontend Skill

## Instructions

1. **Page Structure**
   - Create semantic HTML structure
   - Organize pages by feature or route
   - Separate layout from page content
   - Support responsive breakpoints

2. **Component Design**
   - Build reusable, composable components
   - Keep components small and focused
   - Pass data via props or bindings
   - Avoid tightly coupled components

3. **Layout System**
   - Use flexbox and grid appropriately
   - Define consistent spacing and alignment
   - Create shared layout components (header, footer, sidebar)
   - Handle mobile, tablet, and desktop layouts

4. **Styling**
   - Use consistent color, typography, and spacing scales
   - Prefer utility classes or modular CSS
   - Avoid global style pollution
   - Support theming and dark mode if required

5. **State & Interactions**
   - Manage local and shared state cleanly
   - Handle loading, empty, and error states
   - Provide clear user feedback
   - Avoid unnecessary re-renders

6. **Accessibility**
   - Use semantic elements
   - Ensure keyboard navigation
   - Provide sufficient color contrast
   - Add accessible labels and roles

7. **Performance & UX**
   - Optimize bundle size
   - Lazy-load heavy components
   - Avoid layout shifts
   - Keep interactions fast and predictable

## Best Practices
- Components are APIs, design them carefully
- Mobile-first is not optional
- Consistency beats creativity
- Accessibility is part of quality, not a bonus
- If it looks good but feels wrong, it is wrong

## Example Structure
```tsx
// page
export default function DashboardPage() {
  return (
    <Layout>
      <StatsCard />
      <RecentActivity />
    </Layout>
  )
}

// component
function Button({ label, onClick }) {
  return <button className="btn-primary" onClick={onClick}>{label}</button>
}
