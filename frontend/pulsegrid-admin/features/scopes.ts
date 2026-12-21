import { createAsyncThunk, createSlice } from "@reduxjs/toolkit"
import { toast } from "@/components/ui/toast"

type ApiResponse<T> = {
  status_code: number
  message: string
  data: T
}

export type Scope = {
  name: string
  main_color: string
  icon_name: string
}

const scopesUrl = () =>
  `${process.env.NEXT_PUBLIC_GATEWAY_URL}/api/v1/datapipeline/admin/scopes`

export const listScopes = createAsyncThunk<Scope[], { token?: string }>(
  "admin/listScopes",
  async (_args, thunkAPI) => {
    try {
      const response = await fetch("/api/scopes")
      if (!response.ok) throw new Error(`Unable to load scopes (${response.status})`)
      const payload = (await response.json()) as ApiResponse<Scope[]>
      return payload.data || []
    } catch (error) {
      return thunkAPI.rejectWithValue(error instanceof Error ? error.message : "Unable to load scopes")
    }
  },
)

export const addScopes = createAsyncThunk<Scope[], { token: string; scopes: (Scope | string)[] }>(
  "admin/addScopes",
  async ({ token, scopes }, thunkAPI) => {
    try {
      const response = await fetch(scopesUrl(), {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ scopes }),
      })
      if (!response.ok) throw new Error(`Unable to add scopes (${response.status})`)
      const payload = (await response.json()) as ApiResponse<Scope[]>
      return payload.data || []
    } catch (error) {
      return thunkAPI.rejectWithValue(error instanceof Error ? error.message : "Unable to add scopes")
    }
  },
)

const scopesSlice = createSlice({
  name: "scopes",
  initialState: {
    items: [] as Scope[],
    queue: [] as Scope[],
    isLoading: false,
    isSaving: false,
  },
  reducers: {
    addToScopeQueue: (state, action) => {
      state.queue.push(action.payload)
    },
    removeFromScopeQueue: (state, action) => {
      state.queue = state.queue.filter((_, index) => index !== action.payload)
    },
    clearScopeQueue: (state) => {
      state.queue = []
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(listScopes.pending, (state) => {
        state.isLoading = true
      })
      .addCase(listScopes.fulfilled, (state, action) => {
        state.isLoading = false
        state.items = action.payload
      })
      .addCase(listScopes.rejected, (state) => {
        state.isLoading = false
      })
      .addCase(addScopes.pending, (state) => {
        state.isSaving = true
      })
      .addCase(addScopes.fulfilled, (state, action) => {
        state.isSaving = false
        state.items = action.payload
        state.queue = []
        toast.add({ title: "Scopes updated", description: "Scopes saved successfully.", type: "success" })
      })
      .addCase(addScopes.rejected, (state) => {
        state.isSaving = false
      })
  },
})

export const { addToScopeQueue, removeFromScopeQueue, clearScopeQueue } = scopesSlice.actions
export default scopesSlice.reducer
