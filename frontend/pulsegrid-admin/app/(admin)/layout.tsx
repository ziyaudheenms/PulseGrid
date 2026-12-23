// app/admin/layout.tsx
import { auth, clerkClient } from '@clerk/nextjs/server'
import { redirect } from 'next/navigation'

export default async function AdminLayout({
    children,
}: {
    children: React.ReactNode
}) {
    const { userId } = await auth()

    // 1. Redirect unauthenticated users to sign-in
    if (!userId) {
        redirect('/sign-in')
    }

    // 2. Fetch the user directly to read publicMetadata
    const client = await clerkClient()
    const user = await client.users.getUser(userId)

    if (user.publicMetadata?.role !== 'admin') {
        redirect('/')
    }

    return <>{children}</>
}
