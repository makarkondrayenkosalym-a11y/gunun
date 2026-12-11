package com.makar.gunun.client.renderer;

import com.makar.gunun.item.Glock17Item;
import com.makar.gunun.registry.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.renderer.GeoItemRenderer;

/**
 * GeckoLib renders the animated model only when the weapon is held.
 * Creative inventory, item frames, dropped items and other non-hand contexts
 * use a normal baked item model. This intentionally keeps GUI rendering out
 * of the animated GeoItemRenderer path.
 */
public class Glock17Renderer extends GeoItemRenderer<Glock17Item> {
    public Glock17Renderer() {
        super(new Glock17Model());
    }

    @Override
    public void renderByItem(ItemStack stack,
                             ItemDisplayContext displayContext,
                             PoseStack poseStack,
                             MultiBufferSource bufferSource,
                             int packedLight,
                             int packedOverlay) {
        boolean heldInHand =
                displayContext == ItemDisplayContext.FIRST_PERSON_RIGHT_HAND
                || displayContext == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
                || displayContext == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND
                || displayContext == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;

        if (!heldInHand) {
            Minecraft minecraft = Minecraft.getInstance();
            ItemStack preview = new ItemStack(ModItems.GLOCK_17_DISPLAY.get());
            minecraft.getItemRenderer().renderStatic(
                    preview,
                    displayContext,
                    packedLight,
                    packedOverlay,
                    poseStack,
                    bufferSource,
                    minecraft.level,
                    0
            );
            return;
        }

        super.renderByItem(stack, displayContext, poseStack, bufferSource, packedLight, packedOverlay);
    }
}
