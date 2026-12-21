import {configureStore} from '@reduxjs/toolkit'
import sourceReducer from "@/features/sourceSlice"
import finalCollectionReducer from "@/features/finalCollection"
import scopesReducer from "@/features/scopes"


export const store = configureStore({
    reducer: {
        source : sourceReducer,
        finalCollection : finalCollectionReducer,
        scopes: scopesReducer,
    }
})


// Infer the `RootState` and `AppDispatch` types from the store itself
export type RootState = ReturnType<typeof store.getState>
// Inferred type: {posts: PostsState, comments: CommentsState, users: UsersState}
export type AppDispatch = typeof store.dispatch
