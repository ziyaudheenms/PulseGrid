// lib/redis.ts
import 'server-only'  //making the redis client only be called by the server side of the next js 
import { Redis } from '@upstash/redis';

export const redis = Redis.fromEnv();
