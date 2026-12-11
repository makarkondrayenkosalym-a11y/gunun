package com.makar.gunun.server;

import com.makar.gunun.item.Glock17Item;
import com.makar.gunun.network.GunActionPacket;
import com.makar.gunun.registry.ModItems;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

public final class GunServerActions {
    private static final String NEXT_SHOT_TAG = "gununGlockNextShot";
    private static final int FIRE_INTERVAL_TICKS = 5;
    private static final double MAX_RANGE = 48.0D;

    private GunServerActions() {
    }

    public static void handle(ServerPlayer player, GunActionPacket.Action action) {
        if (player == null || !player.isAlive()) {
            return;
        }

        ItemStack weapon = player.getMainHandItem();
        if (!weapon.is(ModItems.GLOCK_17.get())) {
            return;
        }

        if (action == GunActionPacket.Action.FIRE) {
            fire(player, weapon);
        } else if (action == GunActionPacket.Action.RELOAD) {
            reload(player, weapon);
        }
    }

    private static void fire(ServerPlayer player, ItemStack weapon) {
        ServerLevel level = (ServerLevel) player.level();
        long now = level.getGameTime();
        long nextShot = player.getPersistentData().getLong(NEXT_SHOT_TAG);
        if (now < nextShot) {
            return;
        }

        int loaded = Glock17Item.getLoadedAmmo(weapon);
        if (!player.getAbilities().instabuild && loaded <= 0) {
            level.playSound(null, player.blockPosition(), SoundEvents.CROSSBOW_LOADING_START,
                    SoundSource.PLAYERS, 0.3F, 0.75F);
            return;
        }

        player.getPersistentData().putLong(NEXT_SHOT_TAG, now + FIRE_INTERVAL_TICKS);
        if (!player.getAbilities().instabuild) {
            Glock17Item.setLoadedAmmo(weapon, loaded - 1);
        }

        Glock17Item.trigger(weapon, player, "shoot");
        level.playSound(null, player.blockPosition(), SoundEvents.CROSSBOW_SHOOT,
                SoundSource.PLAYERS, 0.65F, 1.35F);

        Vec3 start = player.getEyePosition();
        Vec3 direction = player.getViewVector(1.0F);
        Vec3 end = start.add(direction.scale(MAX_RANGE));
        Vec3 muzzle = start.add(direction.scale(0.7D)).add(0.0D, -0.08D, 0.0D);
        level.sendParticles(ParticleTypes.CRIT, muzzle.x, muzzle.y, muzzle.z, 3,
                0.015D, 0.015D, 0.015D, 0.01D);

        BlockHitResult blockHit = level.clip(new ClipContext(start, end,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        Vec3 clippedEnd = blockHit.getType() == HitResult.Type.MISS ? end : blockHit.getLocation();

        AABB searchBox = player.getBoundingBox()
                .expandTowards(direction.scale(MAX_RANGE))
                .inflate(1.0D);
        EntityHitResult entityHit = ProjectileUtil.getEntityHitResult(
                level, player, start, clippedEnd, searchBox,
                entity -> entity != player && entity.isPickable() && !entity.isSpectator(),
                0.3F
        );

        if (entityHit != null) {
            Entity target = entityHit.getEntity();
            target.hurt(player.damageSources().playerAttack(player), 7.0F);
            level.sendParticles(ParticleTypes.CRIT, entityHit.getLocation().x,
                    entityHit.getLocation().y, entityHit.getLocation().z,
                    5, 0.08D, 0.08D, 0.08D, 0.05D);
        }
    }

    private static void reload(ServerPlayer player, ItemStack weapon) {
        int loaded = Glock17Item.getLoadedAmmo(weapon);
        int needed = Glock17Item.MAGAZINE_SIZE - loaded;
        if (needed <= 0) {
            player.displayClientMessage(Component.translatable("message.gunun.magazine_full"), true);
            return;
        }

        if (player.getAbilities().instabuild) {
            Glock17Item.setLoadedAmmo(weapon, Glock17Item.MAGAZINE_SIZE);
        } else {
            int moved = 0;
            for (int slot = 0; slot < player.getInventory().getContainerSize() && needed > 0; slot++) {
                ItemStack stack = player.getInventory().getItem(slot);
                if (!stack.is(ModItems.NINE_MM_ROUND.get())) {
                    continue;
                }
                int take = Math.min(needed, stack.getCount());
                stack.shrink(take);
                moved += take;
                needed -= take;
            }

            if (moved == 0) {
                player.displayClientMessage(Component.translatable("message.gunun.no_ammo"), true);
                return;
            }
            Glock17Item.setLoadedAmmo(weapon, loaded + moved);
        }

        Glock17Item.trigger(weapon, player, "reload");
        ServerLevel level = (ServerLevel) player.level();
        level.playSound(null, player.blockPosition(), SoundEvents.CROSSBOW_LOADING_END,
                SoundSource.PLAYERS, 0.55F, 1.2F);
    }
}
