import { createSlice, createAsyncThunk } from "@reduxjs/toolkit"
import { RootState } from "@/store/store"
import { toast } from "@/components/ui/toast"
import { FinalCollectionListItem } from "@/types/finalCollections"

interface listFinalCollectionsArgs {
  token: string,
  current_collection_id?: string | null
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
  } catch (error) {
    return thunkAPI.rejectWithValue(error instanceof Error ? error.message : "Request failed")
  }
})

export const DetailedFinalCollection = createAsyncThunk<
  FinalCollectionListItem,
  listFinalCollectionsArgs,
  { state: RootState } 
>("admin/viewDetailedFinalCollection", async ({ token, current_collection_id }: listFinalCollectionsArgs, thunkAPI) => {
  try {
    const response = await fetch(
      `${process.env.NEXT_PUBLIC_GATEWAY_URL}/api/v1/datapipeline/admin/data/${current_collection_id}`,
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
  } catch (error) {
    return thunkAPI.rejectWithValue(error instanceof Error ? error.message : "Request failed")
  }
})


export const finalCollectionSlice = createSlice({
  name: "finalCollection",
  initialState: {
    isLoading: false,
    finalCollections: [] as FinalCollectionListItem[],
    last_seen_id: null as string | null,  //initially the last_seen_id can be null as it goes forward we will get last seen IDs
    reached_end: false,
    detailedCollectionReport: {
      loading: false,
      data: null as FinalCollectionListItem | null,
    }
  },
  reducers: { 
  },
  extraReducers: (builder) => {
    builder
      .addCase(listTheFinalCollections.pending, (state) => {
        state.isLoading = true
        console.log("TRYING IT")
        if(state.last_seen_id == null){
          state.finalCollections = []  // making the sources emptyyyyy, so that to get all the fresh data4
          state.reached_end = false
        }

      })
      .addCase(listTheFinalCollections.fulfilled, (state, action) => {
        state.isLoading = false
        const response = action.payload as { status_code?: number; message?: string; data?: { final_out_data?: FinalCollectionListItem[]; last_cursor?: string } }
        
        if (response.status_code === 200) {
          toast.add({
            title: "here the final collections",
            description: response.message,
            type: "success"

          })
          if ((response.data?.final_out_data?.length || 0) < 25){
            state.reached_end = true
          }
          state.finalCollections = [
            ...state.finalCollections,
            ...(response.data?.final_out_data || []),
          ]
          state.last_seen_id = response.data?.last_cursor || null
        }
        else if (response.status_code === 204 ) {
          toast.add({
            title: "Fetch Error",
            description: "Unfortunalty We Cant Find Any Collections",
            type: "error"
          })
        }
      })
      .addCase(DetailedFinalCollection.pending, (state) => {
        state.detailedCollectionReport.loading = true
        console.log("TRYING IT")
        state.detailedCollectionReport.data= null  // making the data emptyyyyy, so that to get all the fresh data4
      })
      .addCase(DetailedFinalCollection.fulfilled, (state, action) => {
        state.detailedCollectionReport.loading = false
        const response = action.payload as { status_code?: number; message?: string; data?: FinalCollectionListItem }
        
        if (response.status_code === 200) {
          toast.add({
            title: "Detailed Collection Report",
            description: response.message,
            type: "success"

          })
          state.detailedCollectionReport.data = response.data || null
        }
        else if (response.status_code === 404 ) {
          toast.add({
            title: "Fetch Error",
            description: "Unfortunalty We Cant Generate Collection Report",
            type: "error"
          })
        }
      })
      .addCase(DetailedFinalCollection.rejected, (state) => {
        state.detailedCollectionReport.loading = false
      })
  },
})

//used to export the actions -> the inbuild actions present to update the state.
export default finalCollectionSlice.reducer
