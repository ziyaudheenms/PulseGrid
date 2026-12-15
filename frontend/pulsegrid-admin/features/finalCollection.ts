import { createSlice, createAsyncThunk } from "@reduxjs/toolkit"
import { RootState } from "@/store/store"
import { toast } from "@/components/ui/toast"
import { FinalCollectionListItem } from "@/types/finalCollections"

interface listFinalCollectionsArgs {
  token: string,
}

export const listTheFinalCollections = createAsyncThunk<
  FinalCollectionListItem[],
  listFinalCollectionsArgs,
  { state: RootState } 
>("admin/viewFinalCollections", async ({ token}: listFinalCollectionsArgs, thunkAPI) => {
  // thunkAPI is used to access the state
  const state = thunkAPI.getState()
  
  try {
    const response = await fetch(
      state.finalCollection.last_seen_id ? `${process.env.NEXT_PUBLIC_GATEWAY_URL}/api/v1/datapipeline/admin/data/?last_seen_id=${state.finalCollection.last_seen_id}` : `${process.env.NEXT_PUBLIC_GATEWAY_URL}/api/v1/datapipeline/admin/data`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
      }
    )

    if (!response.ok) {
      const errorData = await response.json()
      return thunkAPI.rejectWithValue(errorData.message || "Request failed")
    }

    console.log(response)
    return response.json()
  } catch (error: any) {
    return thunkAPI.rejectWithValue(error.message)
  }
})

export const finalCollectionSlice = createSlice({
  name: "finalCollection",
  initialState: {
    isLoading: false,
    finalCollections: [] as FinalCollectionListItem[],
    last_seen_id: null as string | null,  //initially the last_seen_id can be null as it goes forward we will get last seen IDs
    reached_end: false
  },
  reducers: { 
  },
  extraReducers: (builder) => {
    builder
      .addCase(listTheFinalCollections.pending, (state, action) => {
        state.isLoading = true
        console.log("TRYING IT")
        if(state.last_seen_id == null){
          state.finalCollections = []  // making the sources emptyyyyy, so that to get all the fresh data4
          state.reached_end = false
        }

      })
      .addCase(listTheFinalCollections.fulfilled, (state, action) => {
        state.isLoading = false
        const response = action.payload as any
        
        if (response.status_code === 200) {
          toast.add({
            title: "here the final collections",
            description: response.message,
            type: "success"

          })
          if (response.data.final_out_data.length < 25 || response.data.final_out_data.length == 0){
            state.reached_end = true
          }
          state.finalCollections = [
            ...state.finalCollections,
            ...response.data.final_out_data,
          ]
          state.last_seen_id = response.data.last_cursor  // updating the last cursor
        }
        else if (response.status_code === 204 ) {
          toast.add({
            title: "Fetch Error",
            description: "Unfortunalty We Cant Find Any Collections",
            type: "error"
          })
        }
      })
  },
})

//used to export the actions -> the inbuild actions present to update the state.
export default finalCollectionSlice.reducer
