'use client'

import React, { useEffect } from 'react'
import { useAuth } from '@clerk/nextjs'

function Page() {
  const { getToken } = useAuth()

  useEffect(() => {
    const checkHealth = async () => {
      const token = await getToken()
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_GATEWAY_URL}/api/v1/datapipeline/admin/trigger`,
        {
          method: 'GET',
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      )

      console.log(response)
      console.log(await response.text())
    }

    checkHealth()
  }, [getToken])

  return <div>page</div>
}

export default Page
