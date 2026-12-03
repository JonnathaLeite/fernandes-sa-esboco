<?php
/**
 * Card de artigo usado na Home, no Blog e em "Leia também".
 *
 * @package FernandesSa
 */

?>
<article class="post-card">
	<a class="post-card-capa" href="<?php the_permalink(); ?>" tabindex="-1" aria-hidden="true">
		<?php fs_imagem_do_artigo(); ?>
	</a>
	<div class="post-card-texto">
		<p class="post-card-tema"><?php echo esc_html( fs_tema_do_artigo() ); ?></p>
		<h3><a href="<?php the_permalink(); ?>"><?php the_title(); ?></a></h3>
		<p><?php echo esc_html( get_the_excerpt() ); ?></p>
		<a class="post-card-mais" href="<?php the_permalink(); ?>">Leia mais <span aria-hidden="true">»</span></a>
	</div>
	<time datetime="<?php echo esc_attr( get_the_date( 'Y-m-d' ) ); ?>"><?php echo esc_html( get_the_date( 'j \d\e F \d\e Y' ) ); ?></time>
</article>
