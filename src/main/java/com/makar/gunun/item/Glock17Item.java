package com.makar.gunun.item;

import com.makar.gunun.Gunun;
import com.makar.gunun.client.renderer.Glock17Renderer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;
import software.bernie.geckolib.animatable.GeoItem;
import software.bernie.geckolib.animatable.SingletonGeoAnimatable;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.function.Consumer;

public class Glock17Item extends Item implements GeoItem {
    public static final int MAGAZINE_SIZE = 17;
    public static final String AMMO_TAG = "GununLoadedAmmo";

    private static final RawAnimation AIM = RawAnimation.begin().thenLoop("animation.glock17.aim");
    private static final RawAnimation AIM_END = RawAnimation.begin().thenPlay("animation.glock17.aim_end");
    private static final RawAnimation SHOOT = RawAnimation.begin().thenPlay("animation.glock17.shoot");
    private static final RawAnimation RELOAD = RawAnimation.begin().thenPlay("animation.glock17.reload");

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public Glock17Item(Properties properties) {
        super(properties);
        SingletonGeoAnimatable.registerSyncedAnimatable(this);
    }

    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(new IClientItemExtensions() {
            private Glock17Renderer renderer;

            @Override
            public net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer getCustomRenderer() {
                if (renderer == null) {
                    renderer = new Glock17Renderer();
                }
                return renderer;
            }
        });
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "Actions", 0, state -> PlayState.STOP)
                .triggerableAnim("aim", AIM)
                .triggerableAnim("aim_end", AIM_END)
                .triggerableAnim("shoot", SHOOT)
                .triggerableAnim("reload", RELOAD));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && level instanceof ServerLevel) {
            trigger(stack, player, "aim");
        }
        player.startUsingItem(hand);
        return InteractionResultHolder.consume(stack);
    }

    @Override
    public void releaseUsing(ItemStack stack, Level level, LivingEntity entity, int timeLeft) {
        if (!level.isClientSide && entity instanceof Player player) {
            trigger(stack, player, "aim_end");
        }
    }

    @Override
    public int getUseDuration(ItemStack stack) {
        return 72_000;
    }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return UseAnim.NONE;
    }

    public static int getLoadedAmmo(ItemStack stack) {
        return stack.getOrCreateTag().getInt(AMMO_TAG);
    }

    public static void setLoadedAmmo(ItemStack stack, int amount) {
        stack.getOrCreateTag().putInt(AMMO_TAG, Math.max(0, Math.min(MAGAZINE_SIZE, amount)));
    }

    public static void trigger(ItemStack stack, Player player, String animation) {
        if (player.level() instanceof ServerLevel serverLevel && stack.getItem() instanceof Glock17Item item) {
            long instanceId = GeoItem.getOrAssignId(stack, serverLevel);
            item.triggerAnim(player, instanceId, "Actions", animation);
        }
    }
}
