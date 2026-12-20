"use client"

import { useEffect } from "react"

export function DetailRouteMarker() {
  useEffect(() => {
    sessionStorage.setItem(
      "pulsegrid-finalCollections-from-detail",
      String(Date.now())
    )
  }, [])

  return null
}
