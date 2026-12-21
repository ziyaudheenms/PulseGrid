"use client"

import { FormEvent, useState } from "react"
import { useAuth } from "@clerk/nextjs"
import { Plus } from "lucide-react"
import { useAppDispatch } from "@/lib/redux/hook"

import { addScopes, Scope } from "@/features/scopes"
import { Button } from "@/components/ui/button"

export function ManageScopes({ onChange }: { onChange: (scopes: Scope[]) => void }) {
  const { getToken } = useAuth()
  const dispatch = useAppDispatch()
  const [value, setValue] = useState("")
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState("")

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    const scopes = value.split(",").map((scope) => scope.trim()).filter(Boolean)
    if (!scopes.length) return

    setSaving(true)
    setError("")
    try {
      const token = await getToken()
      const result = await dispatch(addScopes({ token: token || "", scopes }))
      if (addScopes.fulfilled.match(result)) onChange(result.payload)
      setValue("")
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Unable to add scopes")
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="border-t border-border px-5 py-4 sm:px-6">
      <form onSubmit={submit} className="flex items-end gap-2">
        <div className="min-w-0 flex-1">
          <label htmlFor="new-scope" className="mb-2 block text-sm font-medium">Add scopes</label>
          <input
            id="new-scope"
            value={value}
            onChange={(event) => setValue(event.target.value)}
            placeholder="e.g. Politics, Lifestyle"
            className="h-9 w-full rounded-md border border-border bg-background px-3 text-sm outline-none focus:ring-2 focus:ring-ring"
          />
        </div>
        <Button type="submit" className="h-9 gap-2" disabled={saving}>
          <Plus className="size-4" />
          Add
        </Button>
      </form>
      {error && <p className="mt-2 text-xs text-destructive">{error}</p>}
    </div>
  )
}
